"""Real, offline edit. Run under Python 3 with ffmpeg and ffprobe."""
import argparse
from pathlib import Path
import json
import subprocess as sp
import sys
import tempfile

repo=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument("--cli",type=Path,default=repo/"skills/animal-video-director/scripts/avd.py")
cli=parser.parse_args().cli.resolve()
sys.path.insert(0,str(cli.parent))
import captions
from project import dump, load


def test():
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        p=d/"职场 续集"
        def call(cmd,*args,fail=None):
            r=sp.run([sys.executable,"-B",cli,cmd,p,*map(str,args)],text=True,capture_output=True)
            if fail:
                assert r.returncode and fail in r.stderr,(args,fail,r.stderr)
                return
            assert not r.returncode,(cmd,args,r.stderr)
            return json.loads(r.stdout)
        call("new","--template","overtime","--mode","auto","--sound","silent")
        assert call("plan")["seconds"]==24
        assert call("flow")["spec"]["first"]=="hamster.jpg"
        assert call("status")["budget"]==0
        sequel=d/"meeting"
        def second(*args):
            return json.loads(sp.check_output([sys.executable,"-B",cli,args[0],sequel,*args[1:]],text=True))
        second("new","--template","five-minutes")
        board=second("plan")
        assert board["shots"]==6 and board["seconds"]==24 and len(load(sequel/"voice-plan.json"))==8
        assert second("flow")["action"]=="plan" and second("status")["budget"]==0
        assert load(sequel/"cast/active.json")==load(p/"cast/active.json")
        film=p/"film.json"
        f=load(film)
        assert len(f["notices"])==3
        f.update(takes={"C":dict(seconds=3,prompt="Look up.",cast=["R"])},pilot="C",
                 shots=[dict(id="S",take="C",src=[.5,2.5],before="tired",action="blink",
                            after="happy",check="watch eyes")],
                 notices=[dict(start=.12,end=1.15,sender="老板",clock="17:59",text="开会")])
        cue=f["captions"][-1]
        cue.update(start=.6,end=1.3,sync=dict(shot="S",event="look",offset=.1),emphasis="pop")
        f["captions"]=[cue]
        dump(film,f)
        dump(p/"publicity.json",dict(until=1.4,headline="开会",post="五分钟。"))
        src=d/"moving.mp4"
        sp.run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=s=180x320:r=24:d=3",
                "-threads","2","-c:v","libx264",src],check=True)
        call("ingest","C",src)
        step=call("flow")
        assert step["action"]=="watch" and Path(step["dailies"]["contact"]).is_file()
        notes=load(Path(step["dailies"]["template"]))
        notes.update(decision="adapt",notes=dict.fromkeys(notes["notes"],"Test pattern, moving bands"),
                     issues=[dict(kind="contact",src=[1,1.23],note="test insert")])
        dump(d/"notes.json",notes)
        call("dailies","C","--review",d/"notes.json")
        watch=["C","adapt","--at","1.6","--note","A synthetic motion cue"]
        call("flow-watch",*watch,"--event","look=3",fail="event outside")
        assert call("flow-watch",*watch)["action"]=="revise"
        call("flow-finish","early",fail="revise")
        call("follow",fail="mark event")
        f["shots"][0]["inserts"]=[dict(frames=[11,18],zoom=1.6,**{"from":[.2,.4],"via":[1,.1],"to":[.1,.6]})]
        dump(film,f)
        assert call("flow-watch",*watch,"--event","look=1.4")["action"]=="follow"
        call("follow",fail="visible --beat")
        call("flow-watch",*watch,"--beat","nod","--event","look=.3")
        call("follow","--apply",fail="outside trim")
        call("flow-watch",*watch,"--beat","nod","--event","look=2.2")
        call("follow","--apply",fail="outside film")
        call("flow-watch",*watch,"--beat","nod","--event","look=1.4")
        assert call("follow")["changes"][0]["after"]==[1.0,"收到，老板。"]
        assert load(film)==f
        call("flow-finish","early",fail="dialogue no longer matches")
        call("follow","--apply")
        assert call("follow")["changes"]==[]
        assert load(film)["captions"][0]["text"]=="收到，老板。"
        assert load(p/"voice-plan.json")==[] and load(p/"sound-plan.json")["mode"]=="silent"
        assert load(next((p/"archive").glob("before-follow-*")))==f
        res=call("flow-finish","episode","--captioned")
        assert res["frames"]==48 and res["seconds"]==2 and res["publicity"]["at"]<1.4
        assert Path(res["publicity"]["cover"]).is_file()
        assert Path(res["notices"]).is_file() and "开会" in Path(res["notices"]).read_text()
        assert "收到" in Path(res["srt"]).read_text() and r"\t(0,82" in Path(res["ass"]).read_text()
        assert call("flow")["action"]=="review-export"
        review=next((p/"dailies").rglob("review.json"))
        original=load(review)
        dump(review,dict(original,against={"take":"other","sha256":"0"*64}))
        assert call("flow")["action"]=="recheck"
        dump(review,original)
        assert call("flow")["action"]=="review-export"
        assert call("status")["occupied"]==0
        call("flow-watch",*watch,"--beat","grin","--event","look=1.4")
        assert call("follow")["changes"][0]["after"][1]=="好的，老板。"
        f["shots"][0]["inserts"][0]["frames"]=[8,49]
        dump(film,f)
        call("plan",fail="insert frame ranges")
        f["shots"][0]["inserts"][0]["frames"]=[8,40]
        f["captions"][0]["scale"]=1.9
        dump(film,f)
        call("plan",fail="caption scale")
        print("PASS: 24 s template, current-take evidence, issue gates, event retiming, variants, moving insert, notices, poster.")


if __name__=="__main__":
    test()
