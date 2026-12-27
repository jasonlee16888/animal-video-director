"""Test a shot split without submitting and fit a local effect to a reviewed short trim."""
import argparse
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli",type=Path,default=Path(__file__).resolve().parents[1]/"skills/animal-video-director/scripts/avd.py")
    cli = parser.parse_args().cli.resolve()
    sys.path.insert(0,str(cli.parent))
    from project import load, dump

    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        root = base/"director"

        def call(cmd,*args,fail=None):
            r = sp.run([sys.executable,"-B",cli,cmd,root,*map(str,args)],capture_output=True,text=True,timeout=40)
            if fail:
                assert r.returncode and fail in r.stderr and "Traceback" not in r.stderr,(args,r.stderr)
                return
            assert not r.returncode,(args,r.stderr)
            return json.loads(r.stdout)

        call("new","--template","director","--mode","preview")
        f = load(root/"film.json")
        d = f["shots"][0]["direction"]
        d["beats"] = [[0,2,"果篮的重量把两只爪子带得下沉一截。"],[2,5,"小熊用肩膀发力将篮子托起，细枝擦过耳朵。"],
                      [5,8,"左爪稳住果篮，篮底有几粒干草落下来。"]]
        dump(root/"film.json",f)
        ledger = load(root/"ledger.json")
        assert call("plan")["action_plans"]==1
        parts = load(root/"action-plan.json")["suggestions"][0]["parts"]
        assert [p["src"] for p in parts]==[[0,2],[2,8]] and parts[0]["after"]==parts[1]["before"]
        assert "0–3s 小熊" in parts[1]["prompt"] and "备选拆法" in (root/"storyboard.html").read_text()
        assert ledger==load(root/"ledger.json") and f==load(root/"film.json")
        from project import fingerprint
        before = fingerprint(f, "C01")
        f["shots"][0]["edit_src"] = [1.25,5]
        dump(root/"film.json",f)
        call("plan",fail="captions overlap or exceed")
        f["captions"] = []
        dump(root/"film.json",f)
        call("plan")
        shot = load(root/"edit.json")[0]
        assert shot["src"]==[1.25,5] and shot["planned_src"]==[0,8] and shot["frames"]==90
        assert fingerprint(load(root/"film.json"), "C01")==before
        assert "0–2s 果篮" in load(root/"director.json")["shots"][0]["motion"]
        f["shots"][0]["edit_src"] = [1,8.01]
        dump(root/"film.json",f)
        call("plan",fail="edit_src")
        del f["shots"][0]["edit_src"]
        d["split_after"] = []
        dump(root/"film.json",f)
        assert call("plan")["action_plans"]==0
        d["split_after"] = [1,2]
        dump(root/"film.json",f)
        assert len(load(root/"action-plan.json")["suggestions"])==0
        call("plan")
        assert len(load(root/"action-plan.json")["suggestions"][0]["parts"])==3
        d["split_after"] = [1,3]
        dump(root/"film.json",f)
        call("plan",fail="split_after")

        root = base/"sync"
        call("new","--template","flow-test","--mode","auto")
        f = load(root/"film.json")
        f["captions"] = []
        f["tracks"] = []
        f["sound"] = "mix"
        f["takes"] = {"C01":dict(f["takes"]["C01"],seconds=2)}
        f["shots"] = [dict(f["shots"][0],id="A",take="C01",src=[0,0.5]),
                      dict(f["shots"][0],id="B",take="C01",src=[1,2])]
        dump(root/"film.json",f)
        for inp,name in (("testsrc2=s=320x180:r=24:d=2","source.mp4"),("anoisesrc=d=0.13:r=48000","hit.wav")):
            sp.run(["ffmpeg","-v","error","-f","lavfi","-i",inp,"-threads","2",base/name],check=True)
        call("ingest","C01",base/"source.mp4")
        pack = base/"fx.json"
        fx = dict(file="hit.wav",shot="B",event="touch",offset=-.02,db=-10)
        dump(pack,[fx])
        call("conform","--effects",pack,fail="watch current")
        call("flow-watch","C01","keep","--at",1.4,"--event","touch=1.4","--note","contact")
        dump(pack,[dict(fx,shot="A")])
        call("conform","--effects",pack,fail="outside trim")
        dump(pack,[dict(fx,file="../hit.wav")])
        call("conform","--effects",pack,fail="escapes")
        dump(pack,[fx])
        report = call("conform","--effects",pack)
        assert report["effects"][0]["at"]==.88
        call("conform","--effects",pack)
        tracks = load(root/"film.json")["tracks"]
        assert len(tracks)==1 and tracks[0]["role"]=="foley" and tracks[0]["at"]==.88
        call("cut","timed","--preview","A:B")
        call("flow-watch","C01","adapt","--at",1.5,"--event","touch=1.5","--note","new mark")
        call("cut","stale","--preview","A:B",fail="rerun conform --effects")
        assert call("conform","--effects",pack)["effects"][0]["at"]==.98
    print("OK · action drafts and event-based effects")


if __name__=="__main__":
    main()
