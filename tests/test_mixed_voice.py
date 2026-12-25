"""Offline mixed narration, dialogue and user recordings on a single timeline."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import argparse
import array
import hashlib
import json
import subprocess as sp
import sys

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills" / "animal-video-director"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def excerpt(source, start, length, dest):
    sp.run(["ffmpeg", "-v", "error", "-ss", str(start), "-i", source,
            "-t", str(length), "-map_metadata", "-1", "-ar", "48000", "-ac", "1", dest],
           check=True, timeout=20)


def pcm(path):
    data = sp.check_output(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0",
                            "-ar", "8000", "-ac", "1", "-f", "s16le", "-"], timeout=30)
    samples = array.array("h", data)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=SKILL/"scripts/avd.py")
    cli = parser.parse_args().cli.resolve()

    with TemporaryDirectory() as td:
        p = Path(td)/"episode"
        private = Path(td)/"my recordings"
        private.mkdir()
        film = p/"film.json"
        manifest = private/"voices.json"

        def call(cmd, *args, fail=None):
            result = sp.run([sys.executable, "-B", cli, cmd, p, *args],
                            capture_output=True, text=True, timeout=90)
            if fail:
                assert result.returncode and fail in result.stderr, (cmd, args, result.stderr)
                return
            assert not result.returncode, (cmd, args, result.stderr)
            return json.loads(result.stdout)

        call("new", "--template", "flow-test", "--mode", "auto", "--speech-mode", "mixed")
        f = read(film)
        assert f["speech"] == "mixed"
        f["voice_cast"] = {"旁白": "温柔带笑", "GREY": "有些委屈"}
        f["captions"] = [
            dict(start=.1, end=1.8, speaker="旁白", kind="narration", text="家里没剩几颗了"),
            dict(start=1.94, end=2.2, spoken=False, text="字幕"),
            dict(start=2.25, end=4.3, speaker="GREY", kind="dialogue", text="我花钱来看耳朵的？"),
            dict(start=4.45, end=6, speaker="旁白", kind="narration", text="就拿这一颗"),
            dict(start=6.4, end=7.9, speaker="GREY", kind="dialogue", text="老板，我也来一个",
                 voice_note="这句压低声音", direction="想出主意后叫住老板"),
        ]
        # The bundled speech excerpts exercise ordering and duration, not story continuity.
        save(film, dict(f, speech="auto"))
        call("plan")
        assert read(p/"sound-plan.json")["mode"] == "mixed"
        for choice, reason in [
            (dict(captions=f["captions"][:2]), "requires both"),
            (dict(captions=[dict(f["captions"][0], speaker="GREY")]+f["captions"][1:]), "separate speaker"),
            (dict(captions=[dict(f["captions"][0], kind="other")]+f["captions"][1:]), "requires kind"),
            (dict(captions=[dict(f["captions"][0], speaker="")]+f["captions"][1:]), "requires a speaker"),
            (dict(voice_cast={"旁白": "voice_id"}), "public description"),
            (dict(voice_cast={"GREY": "/private/voice.wav"}), "public description"),
        ]:
            save(film, dict(f, **choice))
            call("plan", fail=reason)
        save(film, f)
        call("plan")
        lines = read(p/"voice-plan.json")
        assert [x["voice_note"] for x in lines] == ["温柔带笑", "有些委屈", "温柔带笑", "这句压低声音"]
        assert [x["kind"] for x in lines] == ["narration","dialogue"]*2
        assert lines[-1]["direction"] == "想出主意后叫住老板"
        assert lines[-1]["file"] == "004.wav"
        assert "温柔带笑" not in (p/"prompts/C01.txt").read_text(encoding="utf-8")

        a = SKILL/"examples/a1/voice-zh.m4a"
        b = SKILL/"examples/b2/voice-zh.m4a"
        names = ["my intro.wav", "first.wav", "close.flac", "redo.wav"]
        for name, (src, at, seconds) in zip(names, [(b,.38,1.75),(a,2.92,2.03),(b,2.28,1.89),(a,6.15,1.52)]):
            excerpt(src, at, seconds, private/name)
        mapping = {"speakers":{"旁白":[names[0],names[2]],"GREY":names[1]},"lines":{"004":names[3]}}
        for bad, reason in [
            (dict(mapping, lines={}), "missing voice recording"),
            (dict(mapping, lines={"005":names[1]}), "unknown spoken line"),
            (dict(mapping, lines={"004":"../outside.wav"}), "escapes project"),
            (dict(mapping, lines={"004":"missing.wav"}), "missing local file"),
            (dict(mapping, speakers=dict(mapping["speakers"], extra="wrong.wav")), "unknown speaker"),
            (dict(mapping, speakers=dict(mapping["speakers"], GREY=[names[1],names[3]])), "unused voice"),
            (dict(mapping, lines={"004":names[1]}), "overlaps"),
            (dict(mapping, voice_id="ref"), "accepts speakers and lines"),
        ]:
            save(manifest, bad)
            call("conform", "--voice-map", manifest, fail=reason)
            assert read(film)==f
        save(manifest, mapping)
        save(film, dict(f, voice_cast={"GREY":"新方向"}))
        call("conform", "--voice-map", manifest, fail="stale voice plan")
        save(film, f)
        call("ingest", "C01", REPO/"media/a1.mp4")
        call("flow-watch", "C01", "keep", "--at", "1.5", "--note", "Regression fixture")
        call("flow-finish", "conflict", "--wordless", "--voice-map", manifest, fail="wordless")
        call("conform", "--voice-map", manifest, "--speech", private, fail="not allowed")
        room = SKILL/"examples/a1/room.m4a"
        result = call("flow-finish","mixed","--voice-map",manifest,"--room",room,
                      "--compare","--captioned","--no-publicity")
        assert result["speech_mode"]=="mixed"
        assert Path(result["captioned"]).is_file() and Path(result["wordless"]).is_file()
        report = call("review", "mixed")
        assert report["voice_tracks"]==4 and report["ducking"] and report["frames"]==192
        actual = read(film)
        assert [round(c["end"],2) for c in actual["captions"]]==[1.85,2.2,4.28,6.34,7.92]
        tracks = [t for t in actual["tracks"] if t["role"]=="voice"]
        assert [t["sha256"] for t in tracks]==[hashlib.sha256((private/n).read_bytes()).hexdigest() for n in names]
        assert [t["at"] for t in tracks] == [.1,2.25,4.45,6.4]
        # Verify the actual dialogue in the rendered MP4, independent of track metadata.
        dubbed, bed = pcm(result["captioned"]), pcm(result["wordless"])
        for t, name in zip(tracks, names):
            ref = pcm(private/name)
            start = round(t["at"]*8000)
            heard = [x-y for x,y in zip(dubbed[start:start+len(ref)], bed[start:start+len(ref)])]
            dot = sum(x*y for x,y in zip(ref, heard))
            energy = (sum(x*x for x in ref)*sum(x*x for x in heard))**.5
            assert dot > .55*energy, ("wrong or missing recording", name)
        assert "字幕" in Path(result["srt"]).read_text(encoding="utf-8")
        with ZipFile(result["kit"]) as z:
            assert set(z.namelist())=={"clean.mp4","clean.srt","clean.ass","wordless.mp4"}
            text=z.read("clean.srt").decode()
            assert "有些委屈" not in text and "旁白" not in text
        for file in p.rglob("*.json"):
            text=file.read_text(encoding="utf-8")
            assert str(private) not in text and all(name not in text for name in names)
        call("conform", "--voice-map", manifest, "--room", room)
        assert read(film)==actual
        save(film,dict(actual,voice_cast={"GREY":"换种说法"}))
        call("cut","stale","--require-voice",fail="cue changed")
        save(film,dict(actual,speech="wordless"))
        call("plan")
        assert read(p/"voice-plan.json")==[]
        call("conform", "--voice-map", manifest,fail="wordless")
        print("PASS: mixed speech, role and line casting, local imports, private paths, cue sync, alternate and burned export.")


if __name__ == "__main__":
    main()
