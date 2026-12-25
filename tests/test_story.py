"""Offline checks. No UI, remote calls, bills or live viewer feedback."""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tempfile

def main():
    root=Path(__file__).resolve().parents[1]
    parser=argparse.ArgumentParser()
    parser.add_argument("--cli",type=Path,default=root/"skills/animal-video-director/scripts/avd.py")
    cli=parser.parse_args().cli.resolve()

    def call(*args,fail=None):
        r=subprocess.run([sys.executable,"-B",str(cli),*map(str,args)],capture_output=True,text=True)
        if fail:
            assert r.returncode and fail in r.stderr, (args,r.stderr)
            return
        assert not r.returncode,(args,r.stderr)
        return json.loads(r.stdout)
    def get(file):
        return json.loads(file.read_text(encoding="utf-8"))
    def put(file,obj):
        file.write_text(json.dumps(obj,ensure_ascii=False),encoding="utf-8")

    with tempfile.TemporaryDirectory() as d:
        b=Path(d)
        p=b/"unread"
        call("new",p,"--template","holiday","--mode","auto")
        plan=call("plan",p)
        assert plan["story"]=="unread" and plan["seconds"]==40 and not plan["issues"]
        f=get(p/"film.json")
        assert "office." not in f["world"] and len(get(p/"voice-plan.json"))==9
        text=(p/"screen.txt").read_text(encoding="utf-8")
        assert "BOSS" not in text and "声音2" in text
        assert f["title"] not in text and f["story"]["goal"] not in text
        assert f["story"]["required_lines"][0] in text and "返程航班" in text
        assert call("flow",p)["action"]=="story-review"
        call("hold",p,"offline","C01",0,"--model","test",fail="story-review")
        assert call("status",p)["generations"]==0
        answer=get(p/"reading-form.json")
        answer.update(method="self",goal="休假",change="公司来电",ending="飞机",gap="检查时间",verdict="revise")
        put(p/"test.json",answer)
        assert call("story",p,"--review",p/"test.json")["state"]=="revise"
        assert call("flow",p)["state"]=="revise"
        answer.update(verdict="pass")
        put(p/"test.json",answer)
        call("story",p,"--review",p/"test.json",fail="gap")
        answer.update(gap="")
        put(p/"test.json",answer)
        assert call("story",p,"--review",p/"test.json")["state"]=="pass"
        assert call("flow",p)["action"]=="prepare"
        assert call("status",p)["occupied"]==0
        f["shots"][0]["screen"]+=" 鸟从窗外飞过。"
        put(p/"film.json",f)
        assert call("flow",p)["state"]=="stale"
        call("story",p,"--review",p/"test.json",fail="stale")
        f["story"]["links"]=[]
        f["captions"]=[]
        f["story"]["target_seconds"]=12
        put(p/"film.json",f)
        check=call("story",p)
        assert check["state"]=="fix" and len(check["issues"])>=12
        assert check["delivery"]==dict(voice=True,subtitles=True,ambience=True)
        other=b/"other"
        call("new",other,"--story","--idea","一只蓝色寄居蟹","--ratio","16:9",
             "--speech-mode","wordless")
        g=get(other/"film.json")
        assert not g["cast"] and not g["shots"] and g["brief"]=="一只蓝色寄居蟹"
        g.update(subtitles=False,world="Lunar tide.",cast={"A":"blue hermit crab"},
                 shots=[dict(id="A",take="A",src=[0,8],action="enter",before="outside",
                             after="inside",screen="蓝色寄居蟹钻进头盔。",check="shell")],
                 takes={"A":dict(cast=["A"],seconds=8,prompt="Climb into the helmet.")})
        g["story"].update(goal="找新家",hook="蓝色寄居蟹",payoff="玻璃反光",sound="潮汐")
        put(other/"film.json",g)
        r=call("story",other)
        assert r["state"]=="unread" and r["delivery"]==dict(voice=False,subtitles=False,ambience=True)
        g["story"]["source"]=dict(title="拍摄笔记",record="潮汐",invention="玻璃反光",shots=["MISSING"])
        put(other/"film.json",g)
        assert call("story",other)["state"]=="fix"
        g["story"]["source"]["shots"]=["A"]
        put(other/"film.json",g)
        assert call("story",other)["state"]=="unread"
        g["sound"]="silent"
        put(other/"film.json",g)
        assert not any(call("story",other)["delivery"].values())
        g.update(sound="mix",speech="auto",story_beat="visual",captions=[dict(start=1,end=2,text="听到了吗")])
        put(other/"film.json",g)
        assert call("story",other)["delivery"]["voice"]
        assert "听到了吗" in (other/"screen.txt").read_text(encoding="utf-8")
        print("PASS: input preservation, two boards, neutral reading, review, stale and blocked paths, opt-outs.")

if __name__=="__main__":
    main()
