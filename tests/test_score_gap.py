"""Sample-accurate score gates in full exports, trims and alternative cuts."""
import argparse
import array
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser()
    repo = Path(__file__).resolve().parents[1]
    parser.add_argument("--cli", type=Path, default=repo/"skills/animal-video-director/scripts/avd.py")
    cli = parser.parse_args().cli.resolve()
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)/"scene"

        def call(cmd,*args):
            p = sp.run([sys.executable,"-B",cli,cmd,root,*args],capture_output=True,text=True,timeout=50)
            assert not p.returncode, p.stderr
            return json.loads(p.stdout)

        def energy(path,t):
            raw = sp.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",path,"-t","0.08",
                                   "-vn","-ar","48000","-ac","1","-f","s16le","-"])
            samples = array.array("h",raw)
            assert len(samples) > 3000
            return (sum(v*v for v in samples)/len(samples))**.5

        call("new","--template","flow-test","--mode","auto")
        call("ingest","C01",repo/"media/a1.mp4")
        f = json.loads((root/"film.json").read_text())
        # A steady test tone for the score and very quiet ambience underneath.
        for role, db in [("score",0),("room",-27)]:
            sp.run(["ffmpeg","-v","error","-f","lavfi","-i","sine=f=800:r=48000:d=8",
                    root/"audio"/(role+".wav")],check=True)
            f["tracks"].append(dict(role=role, file="audio/"+role+".wav", db=db,
                                    seconds=7.5 if role=="score" else 8, at=.5 if role=="score" else 0))
        (root/"film.json").write_text(json.dumps(f))
        sheet = dict(score="test signal",reveals=[dict(at=2, event="gate", cut_score=True,resume=3.5),
                                                  dict(at=5, event="rest",cut_score=True)])
        (root/"beats.json").write_text(json.dumps(sheet))
        full = call("cut","full")["path"]
        assert energy(full,1.75)>1000 and energy(full,4)>1000
        assert 25<energy(full,2.1)<200 and 25<energy(full,6)<200
        assert call("review","full")["beats"]["score_gaps"] == [[2,3.5],[5,8]]
        part = call("cut","part","--preview","S03")["path"]
        assert 25<energy(part,0.15)<200 and energy(part,.7)>1000 and 25<energy(part,2.4)<200
        # A single score stem must still encode a labeled stereo AAC stream.
        f["tracks"] = f["tracks"][:1]
        (root/"film.json").write_text(json.dumps(f))
        solo = call("cut","score","--preview","S03")["path"]
        assert energy(solo,.1)<4 and energy(solo,.7)>1000
        f["tracks"].append(dict(role="room",file="audio/room.wav",db=-27,seconds=8,at=0))
        (root/"film.json").write_text(json.dumps(f))
        # Cached beat-plan.json must never override a changed source sheet.
        sheet["reveals"][0]["resume"]=4.7
        (root/"beats.json").write_text(json.dumps(sheet))
        again = call("cut","later","--preview","S03")["path"]
        assert 25<energy(again,.7)<200 and energy(again,1.8)>1000
    print("PASS: gap, resume, late score start, retained room, partial preview and recut.")


if __name__=="__main__":
    main()
