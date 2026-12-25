"""Integration checks. Run from the repository root, optionally passing a >=6s audio file."""
from pathlib import Path
import json, subprocess, sys, tempfile
BASE=Path(__file__).resolve().parents[1]
CLI=BASE/"skills/animal-video-director/scripts/avd.py"
if "--cli" in sys.argv:
    i=sys.argv.index("--cli")
    CLI=Path(sys.argv.pop(i+1)).resolve()
    sys.argv.pop(i)
sys.dont_write_bytecode=True
sys.path.insert(0,str(CLI.parent))
import captions

def call(*args,fail=None,script=CLI):
    r=subprocess.run([sys.executable, str(script), *map(str,args)],text=True,capture_output=True)
    if fail:
        assert r.returncode and fail in r.stderr, (args,fail,r.stderr)
        return
    assert not r.returncode,(args,r.stderr,r.stdout)
    return json.loads(r.stdout) if script==CLI else r.stdout.strip()

def check_examples():
    for style,duration in (("A1",10),("B2",20),("B4",20)):
        times=[]
        for lang in ("zh","en"):
            cues=captions.clean(captions.example(style,lang),duration)
            path=CLI.parents[1]/"examples"/style.lower()/(lang+".srt")
            plain=captions.read_srt(path)
            assert captions.srt(plain)==captions.srt(cues)
            times.append([(c["start"],c["end"]) for c in plain])
            ass=captions.ass(cues,style,1920,1080)
            assert ass.count("Dialogue: ")==len(cues)
        assert times[0]==times[1]

def check_import(source):
    script=CLI.with_name("captions.py")
    subs=source.with_suffix(".srt")
    out=source.parent/"recaption"
    args=(source,out,"--style","B2","--srt",subs)
    for timing,error in (("bad timestamp","timing"),("00:00:08,500","exceed")):
        subs.write_text(f"1\n00:00:00,250 --> {timing}\nHello\n",encoding="utf8")
        call(*args,script=script,fail=error)
        assert not out.exists()
    subs.write_bytes(b"\xef\xbb\xbf1\r\n00:00:00,250 --> 00:00:01,100\r\nHello\r\n")
    call(*args,script=script)
    assert (out/"captioned.mp4").stat().st_size>0
    assert captions.read_srt(out/"captions.srt")==[dict(start=.25,end=1.1,text="Hello")]

check_examples()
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
    check_import(m)
    assert call("ingest",p,"C02",m,"--job","take1")["occupied"]==12
    call("ingest",p,"C03",m,fail="duplicate media")
    call("cut",p,"full",fail="preview mode")
    f["captions"]=[dict(start=5,end=7,text="在找什么",position="top"),
                   dict(start=8,end=13,text="帆船呢",accent="帆船")]
    if len(sys.argv)>1:
        import shutil
        wav=Path(sys.argv[1])
        shutil.copy(wav,p/"audio"/wav.name)
        f["tracks"]=[dict(file="audio/"+wav.name,role="foley",at=6,seconds=6)]
    save()
    cut=["cut",p,"first","--preview","S03:S04"]
    assert call(*cut)["frames"]==144
    call(*cut,fail="fresh version")
    d=p/"exports/first"
    assert (d/"preview.mp4").stat().st_size>0 and (d/"captioned.mp4").is_file()
    assert captions.read_srt(d/"captions.srt")==[
        dict(start=0,end=1,text="在找什么"),dict(start=2,end=6,text="帆船呢")]
    ass=(d/"captions.ass").read_text(encoding="utf8")
    assert "0:00:00.00,0:00:01.00" in ass and "0:00:02.00,0:00:06.00" in ass
    assert r"\an8" in ass and r"\c&H" in ass
    assert call("review",p,"first","--captioned")["frames"]==144
    call("cut",p,"sidecars","--preview","S03:S04","--no-burn")
    side=p/"exports/sidecars"
    assert (side/"preview.mp4").is_file() and not (side/"captioned.mp4").exists()
    for name in ("captions.srt","captions.ass"):
        assert (side/name).read_bytes()==(d/name).read_bytes()
    assert call("review",p,"first","--at","2.0")["picture"]=="unchecked"
    assert len(list(d.glob("*.png")))==5
    call("cut",p,"../bad","--preview","S03:S04",fail="invalid ID")
    f["captions"]=[]
    save()
    call("cut",p,"missing","--preview","S03","--burn",fail="no captions")
    assert not (p/"exports/missing").exists()
    f["cast"]["R01"]="蓝领巾"
    save()
    assert call("status",p)["recheck"]==["C02"]
    call("cut",p,"revised","--preview","S03",fail="changed")
    f["shots"][0]["src"]=[2,9]
    save()
    call("plan",p,fail="bounds")
    print("PASS: 32 s plan, quote guard, interrupted jobs, media identity, 6 s preview, six demo SRTs, import, ASS, auto burn, sidecars, five contact frames, revisions.")
