"""Exercise local poster selection, spoiler boundaries and immutable reruns with the real CLI."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=REPO/"skills/animal-video-director/scripts/avd.py")
    cli = parser.parse_args().cli.resolve()

    def avd(*args, fail=None):
        result = subprocess.run([sys.executable, "-B", cli, *args], capture_output=True, text=True)
        if fail:
            assert result.returncode and fail in result.stderr, (args, result.stderr)
            return
        assert not result.returncode, (args, result.stderr)
        return json.loads(result.stdout)

    def save(p,data):
        p.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")

    with tempfile.TemporaryDirectory() as td:
        p = Path(td)/"test 空间"
        avd("new",p,"--template","flow-test","--mode","auto","--sound","silent")
        d = p/"exports/v2"
        d.mkdir()
        master = d/"clean.mp4"
        # Half a second of black and then real footage, to check dark-frame rejection.
        subprocess.run(["ffmpeg","-v","error","-i",REPO/"media/a1.mp4","-an",
                        "-vf","scale=512:-2,tpad=start_duration=0.5","-t","4","-r","24",
                        "-c:v","libx264","-threads","2","-preset","ultrafast",master],check=True)
        sha = hashlib.sha256(master.read_bytes()).hexdigest()
        save(d/"review.json",dict(sha256=sha, kind="master", file="clean.mp4", decoded=True, fps=24))
        save(d/"film.json",dict(title="Front row",style="A1",brief="The best cinema seat.",
                               captions=[dict(text="Old line",end=0.7)]))
        (d/"captions.srt").write_text(
            "1\n00:00:00,500 --> 00:00:00,900\nLook!\n\n2\n00:00:02,000 --> 00:00:03,000\nSPOILER\n")
        args = ("publicity",p,"v2")
        out = avd(*args)
        post = Path(out["post"]).read_text(encoding="utf-8")
        assert "Front row" in post and "Look!" in post and "SPOILER" not in post and "Old line" not in post
        assert .5 <= out["at"] < 1.6
        bundle = Path(out["cover"]).parent
        report = json.loads((bundle/"report.json").read_text())
        assert report["master"] == sha and all(.5 <= x["frame"]/24 < 1.6 for x in report["candidates"])
        assert (bundle/"frame.jpg").read_bytes() != (bundle/"cover.jpg").read_bytes()
        avd(*args,fail="fresh --edition")
        avd(*args,"--edition","..",fail="invalid ID")
        avd(*args,"--edition","b","--at","1.6",fail="spoiler cutoff")
        avd(*args,"--edition","b","--until","5",fail="cutoff outside")
        save(p/"publicity.json",dict(headline="{\\an7}spoiler"))
        avd(*args,"--edition","b",fail="plain text")
        save(p/"publicity.json",dict(title="The front row",headline="Rabbit\nAt the movies",
                                     position="top",post="One ticket.\nTwo ears.",tags=["Bunny"],until=1))
        edit = avd(*args,"--edition","b","--at","0.999","--plain")
        assert edit["at"] == 23/24
        assert Path(edit["short"]).read_text() == "The front row\nOne ticket.\n"
        assert "#Bunny" in Path(edit["post"]).read_text()
        assert Path(edit["cover"]).read_bytes() == Path(edit["cover"]).with_name("frame.jpg").read_bytes()
        assert Path(out["post"]).read_text() == post
        assert hashlib.sha256(master.read_bytes()).hexdigest() == sha
        with master.open("ab") as dst:
            dst.write(b"changed")
        avd(*args,"--edition","c",fail="master changed")
        assert not (p/"publicity/v2/c").exists()
        print("PASS: local covers, title, teaser, SRT, cutoff, revisions, plain image and stale source")


if __name__ == "__main__":
    main()
