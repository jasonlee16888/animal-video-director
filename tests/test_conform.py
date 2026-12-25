"""Offline conform exercise with existing local recordings, no model or browser."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "skills/animal-video-director"
CLIP = REPO / "media/a1.mp4"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=SKILL / "scripts/avd.py")
    cli = parser.parse_args().cli.resolve()

    def call(*args, fail=None):
        p = subprocess.run([sys.executable, "-B", cli, *args], text=True, capture_output=True)
        if fail:
            assert p.returncode and fail in p.stderr, (args,p.stderr)
            return
        assert p.returncode == 0, (args,p.stderr)
        return json.loads(p.stdout)

    def audio(src, name, seconds):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vn", "-t", seconds,
                        "-ar", "48000", "-ac", "1", "-y", name], check=True)

    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)/"观影位 test"
        lines = Path(tmp)/"lines"
        lines.mkdir()
        call("new", p, "--template", "flow-test", "--mode", "auto")
        film = p/"film.json"
        def read():
            return json.loads(film.read_text(encoding="utf-8"))
        def save(f):
            film.write_text(json.dumps(f), encoding="utf-8")
        f = read()
        f["shots"] = [f["shots"][2], f["shots"][0]]
        f["captions"] = [
            dict(start=.2, end=1, text="One", speaker="GREY", accent="One"),
            dict(start=1.3, end=2, text="Two", speaker="GREY"),
        ]
        room = SKILL/"examples/a1/room.m4a"
        shutil.copyfile(room, p/"audio/manually.m4a")
        manual = dict(role="foley", file="audio/manually.m4a", at=0, seconds=.1)
        f["tracks"] = [manual]
        save(f)
        call("plan", p)
        call("ingest", p, "C01", CLIP)
        args = ("conform", p, "--speech", lines, "--native-db", "-8")
        voice = SKILL/"examples/a1/voice-zh.m4a"
        audio(voice, lines/"001.wav", "1.2")
        audio(voice, lines/"002.wav", "0.7")
        call(*args, fail="overlaps")
        assert read() == f
        audio(voice, lines/"001.wav", "0.55")
        result = call(*args)
        assert result["preserved"] == 1 and result["scheduled"] == 4
        after = read()
        assert after["captions"][0]["end"] == .75 and after["captions"][0]["accent"] == "One"
        assert after["tracks"][0] == manual
        assert [(t["at"],t["in"],t["seconds"]) for t in after["tracks"][-2:]] == [
            (0, 3, 3.5), (3.5, 0, 1.5)]
        call(*args)
        assert read() == after, "repeated conform accumulated tracks"
        call("conform", p, "--voice", lines/"001.wav", fail="covering the film")
        call("conform", p, "--score", lines/"001.wav", "--score-db", "99", fail="gain")
        assert read() == after
        audio(voice, lines/"full.wav", "5")
        result = call("conform", p, "--voice", lines/"full.wav", "--room", room,
                      "--foley", lines/"001.wav")
        assert result["warnings"] and result["preserved"] == 3
        assert len([t for t in read()["tracks"] if t["role"] == "voice"]) == 1
        call(*args)
        shutil.rmtree(lines)
        rendered = call("cut", p, "test", "--require-voice", "--burn")
        assert Path(rendered["captioned"]).is_file() and rendered["frames"] == 120
        report = call("review", p, "test")
        assert report["ducking"] and report["voice_tracks"] == 2
        changed = read()
        changed["shots"].reverse()
        save(changed)
        call("cut", p, "stale", fail="native audio is stale")
        changed["sound"] = "silent"
        save(changed)
        call("conform", p, "--native-db", "-6", fail="silent")
    print("PASS: native trims, speech timing, manual tracks, attached stems, gain, reruns, stale edits, silence.")


if __name__ == "__main__":
    main()
