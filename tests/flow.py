"""Offline lifecycle smoke test. No external requests or credits."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

REPO = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--cli", type=Path, default=REPO/"skills/animal-video-director/scripts/avd.py")
args = parser.parse_args()


def avd(*cmd, fail=None):
    p = subprocess.run([sys.executable, "-B", args.cli, *map(str,cmd)],capture_output=True,text=True)
    if fail:
        assert p.returncode and fail in p.stderr, (cmd,p.stderr)
        return
    assert not p.returncode, (cmd,p.stderr)
    return json.loads(p.stdout)


with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    p = d/"pilot"
    other = d/"series"
    avd("new",other,"--template","cinema","--mode","auto")
    assert avd("flow",other)["spec"]["take"]=="C02"
    avd("new",p,"--template","flow-test","--mode","preview","--sound","silent")
    avd("plan",p)
    spec = avd("flow",p)["spec"]
    assert spec["outputs"]==1 and spec["first"]=="flow-seat-first.jpg"
    quote=d/"quote.json"
    def save():
        quote.write_text(json.dumps(dict(spec=spec, model="Fixture", credits=7, ready=True)))
    save()
    arm=("flow-arm",p,"j01",quote,"--model","Fixture","--limit",7)
    avd(*arm,fail="over budget")
    avd("budget",p,20,"--max-generations",0)
    assert avd("flow",p)["action"]=="generation-limit"
    avd(*arm,fail="generation-limit")
    avd("budget",p,20,"--max-generations",1)
    avd(*arm[:-1],6,fail="per-take limit")
    avd(*arm[:-3],"Other","--limit",7,fail="model changed")
    spec["outputs"]=2
    save()
    avd(*arm,fail="stale")
    spec["outputs"]=1
    save()
    assert avd(*arm)["action"]=="submit-once"
    assert avd("flow",p)["action"]=="recover"
    avd(*arm,fail="recover")
    avd("job",p,"j01","submitted","matched existing result")
    avd("flow-finish",p,"early",fail="recover")
    raw=d/"browser-download"
    # Exercise a browser download with no filename extension.
    subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=s=1280x720:r=24:d=8",
                    "-vcodec","libx264","-threads","2","-preset","ultrafast","-f","mp4",raw],check=True)
    avd("flow-receive",p,"j01",REPO/"media/a1.mp4",fail="duration")
    assert avd("flow-receive",p,"j01",raw)["action"]=="watch"
    assert avd("flow-receive",p,"j01",raw)["action"]=="watch"
    assert avd("status",p)["occupied"]==7
    avd("flow-finish",p,"early",fail="watch")
    avd("flow-watch",p,"C01","revise","--at",8,"--note","outside",fail="timestamp")
    assert avd("flow-watch",p,"C01","revise","--at",2,"--note","occluded")["action"]=="revise"
    avd(*arm,fail="revise")
    film=p/"film.json"
    f=json.loads(film.read_text())
    f["shots"][1]["punch"]=[1.25,.3,.4]
    f["captions"]=[dict(start=.5,end=1.7,text="Test")]
    film.write_text(json.dumps(f))
    plate=d/"picture.mp4"
    shutil.copyfile(raw,plate)
    assert avd("flow-watch",p,"C01","adapt","--at",2.5,"--note","reframed",
               "--picture",plate)["action"]=="finish-preview"
    out=avd("flow-finish",p,"v01","--captioned")
    assert out["frames"]==192 and out["path"].endswith("preview.mp4")
    with ZipFile(out["kit"]) as kit:
        assert kit.testzip() is None and sorted(kit.namelist())==["clean.ass","clean.mp4","clean.srt"]
    assert avd("flow",p)["action"]=="review-export"
    avd("flow-finish",p,"v01",fail="fresh version")
    Path(out["kit"]).unlink()
    assert avd("flow",p)["action"]=="inspect-export"
    assert avd("status",p)["occupied"]==7
    print("PASS: pilot, live quote guards, restart, extensionless MP4, review, reframe, composite and edit kit.")
