"""Offline regression for casting, disclosure and score timing in the edited film."""
import argparse
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cli", type=Path, default=Path(__file__).resolve().parents[1]/"skills/animal-video-director/scripts/avd.py")
    cli = ap.parse_args().cli.resolve()
    sys.path.insert(0, str(cli.parent))
    from project import dump, load

    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)/"film"

        def call(cmd, *args, fail=None):
            p = sp.run([sys.executable, "-B", cli, cmd, root, *map(str, args)],
                       capture_output=True, text=True, timeout=30)
            if fail:
                assert p.returncode and fail in p.stderr and "Traceback" not in p.stderr, p.stderr
                return
            assert p.returncode == 0, p.stderr
            return json.loads(p.stdout)

        call("new", "--template", "flow-test")
        orig = load(root/"film.json")
        ledger = load(root/"ledger.json")
        report = call("beats", "--sheet", cli.parents[1]/"references/beats.json")
        assert report["state"] == "planned" and report["example"] and not (root/"beat-plan.json").exists()
        sample = load(root/report["file"])
        assert sample["seconds"] == 48 and len(sample["performances"]) == 11
        assert {p["speaker"] for p in sample["performances"]} == {"SCOUT", "RAM", "HERDER"}
        assert [(x["at"], x["end"]) for x in sample["cues"] if x["role"] == "score_gap"] == [(37,48)]
        assert all(c["end"] <= 37 for c in sample["cues"] if c["role"] == "duck")
        assert load(root/"film.json") == orig
        f = dict(orig, speech="dialogue", sound="mix", tracks=[], voice_cast={"a":"温暖", "b":"低哑"},
                 captions=[dict(start=0, end=1, text="一，只", speaker="a", direction="大声问。"),
                           dict(start=2, end=2.5, text="到了", speaker="b")])
        sheet = dict(score="轻鼓", room="风声", voices={"a":"试音甲", "b":"试音甲"},
                     reveals=[dict(setup=.5, at={"shot":f["shots"][1]["id"], "offset":0.5},
                                   event="门开", effect="门响", hold=.6, protect=["一只"], cut_score=True, resume=3)])
        dump(root/"film.json", f)
        assert "表演提示" in str(call("plan")["casting_notes"])
        dump(root/"beats.json", sheet)
        report = call("beats")
        assert report["state"] == "revise"
        assert all(note in str(report["issues"]) for note in ["音色","表演提示","提前","压住"])
        sheet["allow_shared"] = [["a","b"]]
        f["captions"][0]["text"] = "就……"
        f["captions"][1].update(text="一只",start=2.6,end=3.25,direction="小声回答。")
        dump(root/"film.json", f)
        dump(root/"beats.json", sheet)
        assert call("beats")["state"] == "planned"
        assert call("plan")["beats"]["state"] == "planned"
        report = load(root/"beat-plan.json")
        assert report["reveals"][0]["wait"] == 1.5
        assert [(x["at"],x["end"]) for x in report["cues"] if x["role"]=="duck"] == [(0,1),(3,3.25)]
        assert load(root/"ledger.json")==ledger and load(root/"film.json")==f
        dump(root/"beats.json",dict(voices={"a":"甲","b":"乙"}))
        assert call("beats")["state"] == "planned"
        # A line and the music start precisely at the exclusive end of a pause.
        f["captions"][1].update(start=4.6,end=5.3)
        dump(root/"film.json", f)
        dump(root/"beats.json",dict(score="鼓",reveals=[dict(at=4.2, event="门开", hold=.4,
                                                            cut_score=True,resume=4.6)]))
        assert call("beats")["state"] == "planned"
        draft = dict(reveals=[dict(at=4.6, event="亮相", protect=["先别说"])])
        dump(root/"another.json", draft)
        saved = load(root/"beat-plan.json")
        f["subtitles"] = False
        f["captions"].insert(0,dict(start=0.01,end=.3,text="先别说",spoken=False))
        f["captions"][1]["start"]=.4
        dump(root/"film.json", f)
        other = call("beats","--sheet",root/"another.json")
        assert other["file"] == "beat-draft.json" and other["state"] == "planned"
        assert saved == load(root/"beat-plan.json")
        f.update(sound="silent")
        dump(root/"film.json", f)
        dump(root/"beats.json", sheet)
        call("beats")
        silent = load(root/"beat-plan.json")
        assert not silent["performances"] and not silent["cues"]
        sheet["reveals"][0]["at"]["offset"]=8
        dump(root/"beats.json",sheet)
        call("beats",fail="offset outside edited shot")
        sheet["reveals"][0].update(at=2,resume=2.5)
        dump(root/"beats.json",sheet)
        call("beats",fail="resume after")
        sheet["reveals"][0].update(at=2,resume=3,protect="一只")
        dump(root/"beats.json",sheet)
        call("beats",fail="protect needs")


if __name__=="__main__":
    main()
