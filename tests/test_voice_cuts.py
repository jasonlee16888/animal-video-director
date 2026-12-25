"""Offline sound direction, tail regression and A/B export using repository fixtures."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import argparse
import json
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "skills/animal-video-director"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=LOCAL/"scripts/avd.py")
    cli = parser.parse_args().cli.resolve()

    def call(*args, fail=None):
        r = sp.run([sys.executable, "-B", cli, *args], capture_output=True, text=True, timeout=90)
        if fail:
            assert r.returncode and fail in r.stderr, (args, r.stderr)
            return
        assert not r.returncode, (args, r.stderr)
        return json.loads(r.stdout)

    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))

    def video(file):
        return sp.check_output(["ffmpeg","-v","error","-i",file,"-map","0:v:0",
                                "-c","copy","-f","hash","-hash","sha256","-"])

    def pcm(file):
        return sp.check_output(["ffmpeg","-v","error","-i",file,"-map","0:a:0",
                                "-ar","48000","-ac","1","-f","s16le","-"])

    with TemporaryDirectory() as td:
        d = Path(td)
        items = call("styles")
        assert {i["code"] for i in items} == {f"{letter}{n}" for letter in "AB" for n in range(1,7)}
        for code, mode in [("A2","inner"),("A5","dialogue"),("A6","dialogue"),("B1","wordless"),
                           ("A3","dialogue"),("A4","inner"),("B3","inner"),("B5","wordless"),("B6","wordless")]:
            q = d/code
            call("new",q,"--style-pilot",code)
            assert call("plan",q)["seconds"] == (16 if code in {"A2", "A6"} else 8)
            assert (q/f"assets/{code}.jpg").is_file()
            assert read(q/"sound-plan.json")["mode"] == mode
            assert bool(read(q/"voice-plan.json")) == (mode != "wordless")
            assert not call("flow",q)["allow_click"] and call("status",q)["occupied"] == 0
        p = d/"sound"
        call("new",p,"--style-pilot","A5","--mode","preview","--story-beat","explain")
        call("plan",p)
        assert read(p/"sound-plan.json")["mode"] == "narration"
        film = p/"film.json"
        f = read(film)
        f["captions"] = [
            dict(start=.1,end=.9,text="字幕",spoken=False),
            dict(start=1,end=2,text="台词",speaker="R"),
            dict(start=3,end=4,text="无声",spoken=False)]
        f["speech"] = "inner"
        film.write_text(json.dumps(f),encoding="utf-8")
        call("plan",p)
        lines = read(p/"voice-plan.json")
        assert len(lines)==1 and lines[0]["file"]=="001.wav" and lines[0]["text"]=="台词"
        call("ingest",p,"C01",ROOT/"media/looks/a5.mp4")
        call("flow-watch",p,"C01","keep","--at","1.5","--note","Regression fixture")
        # No speech requested from a service. Use an audio excerpt to exercise the graph.
        for src, dest, seconds in [("voice-zh","001",1.1),("room","bed",8)]:
            sp.run(["ffmpeg","-v","error","-i",LOCAL/f"examples/a1/{src}.m4a",
                    "-t",str(seconds),"-ar","48000","-ac","2","-c:a","pcm_s24le",
                    d/(dest+".wav")],check=True)
        call("flow-finish",p,"conflict","--wordless","--speech",d,fail="wordless")
        call("flow-finish",p,"missing","--room",d/"bed.wav",fail="no voice")
        call("conform",p,"--speech",d,"--room",d/"bed.wav")
        assert read(film)["captions"][1]["end"]==2.1
        result=call("flow-finish",p,"both","--captioned","--compare")
        assert result["speech_mode"]=="inner"
        main_cut, alternate = map(Path,(result["path"],result["wordless"]))
        assert video(main_cut)==video(alternate)
        a, b = pcm(main_cut),pcm(alternate)
        assert len(a)==len(b)==8*48000*2 and a!=b
        # After release both decoded mixes must have real background through the last beat.
        for track in (a,b):
            assert any(track[-32000:-2000]),"lost the end of the background"
        assert call("review",p,"both","--wordless")["voice_tracks"]==0
        with ZipFile(result["kit"]) as z:
            assert set(z.namelist())=={"clean.mp4","clean.srt","clean.ass","wordless.mp4"}
            assert z.testzip() is None
        assert call("flow",p)["action"]=="review-export"
        prev=read(film)
        silent=call("flow-finish",p,"bed","--wordless","--sidecars")
        assert read(film)==prev and pcm(silent["path"])==b
        assert call("review",p,"bed")["voice_tracks"]==0
        assert call("status",p)["occupied"]==0
        print("PASS: portrait pilots, treatment choice, non-spoken cues, matching pictures, bed, archive and tail.")


if __name__=="__main__":
    main()
