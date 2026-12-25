"""Integration checks. Run from the repository root, optionally passing a >=6s audio file."""
from pathlib import Path
import json, subprocess, sys, tempfile
BASE=Path(__file__).resolve().parents[1]
CLI=BASE/"skills/animal-video-director/scripts/avd.py"
if "--cli" in sys.argv:
    i=sys.argv.index("--cli")
    CLI=Path(sys.argv.pop(i+1)).resolve()
    sys.argv.pop(i)
def call(*args,fail=None):
    r=subprocess.run([sys.executable, str(CLI), *map(str,args)],text=True,capture_output=True)
    if fail:
        assert r.returncode and fail in r.stderr, (args,fail,r.stderr)
        return
    assert not r.returncode,(args,r.stderr,r.stdout)
    return json.loads(r.stdout)
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/"中文 episode 1"
    call("new",p,"--template","cinema","--sound","mix" if len(sys.argv)>1 else "silent")
    assert call("plan",p)==dict(shots=10,seconds=32.0,takes=5,requested_source_seconds=40)
    hold=["hold",p,"take1","C02","12","--model","local-test"]
    call(*hold,fail="planning mode")
    film=p/"film.json"
    f=json.loads(film.read_text())
    def save():
        film.write_text(json.dumps(f,ensure_ascii=False),encoding="utf8")
    f["mode"]="preview"
    save()
    call(*hold,fail="over budget")
    call("budget",p,20)
    call(*hold)
    call("job",p,"take1","uncertain","network outage")
    call("hold",p,"take2","C02",1,"--model","local-test",fail="in-flight")
    call("job",p,"take1","submitted","confirmed existing job")
    m=p/"src.mp4"
    subprocess.run(["ffmpeg","-loglevel","error","-f","lavfi","-i",
        "testsrc2=size=180x320:rate=24:duration=8","-an","-threads","2","-c:v","libx264",str(m)],check=True)
    assert call("ingest",p,"C02",m,"--job","take1")["occupied"]==12
    call("ingest",p,"C03",m,fail="duplicate media")
    call("cut",p,"full",fail="preview mode")
    f["captions"]=[dict(start=5,end=7,text="在找什么"),dict(start=8,end=13,text="帆船呢")]
    if len(sys.argv)>1:
        import shutil
        wav=Path(sys.argv[1])
        shutil.copy(wav,p/"audio"/wav.name)
        f["tracks"]=[dict(file="audio/"+wav.name,role="foley",at=6,seconds=6)]
    save()
    cut=["cut",p,"first","--preview","S03:S04","--burn"]
    assert call(*cut)["frames"]==144
    call(*cut,fail="fresh version")
    d=p/"exports/first"
    assert (d/"preview.mp4").stat().st_size>0 and (d/"captioned.mp4").is_file()
    srt=(d/"captions.srt").read_text()
    assert "00:00:00,000 --> 00:00:01,000" in srt and "00:00:02,000 --> 00:00:06,000" in srt
    assert call("review",p,"first","--at","2.0")["picture"]=="unchecked"
    assert len(list(d.glob("*.png")))==5
    call("cut",p,"../bad","--preview","S03:S04",fail="invalid ID")
    f["cast"]["R01"]="蓝领巾"
    save()
    assert call("status",p)["recheck"]==["C02"]
    call("cut",p,"revised","--preview","S03",fail="changed")
    f["shots"][0]["src"]=[2,9]
    save()
    call("plan",p,fail="bounds")
    print("PASS: 32 s plan, quote guard, interrupted jobs, media identity, 6 s cut, SRT, burn, five contact frames, revisions.")
