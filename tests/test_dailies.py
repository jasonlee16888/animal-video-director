"""Run offline with Python, FFmpeg and ffprobe. No generated video or paid services needed."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=Path(__file__).resolve().parents[1] /
                        "skills/animal-video-director/scripts/avd.py")
    cli = parser.parse_args().cli.resolve()
    sys.path.insert(0, str(cli.parent))
    import dailies
    from project import dump, load

    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / "运动测试"
        def run(cmd, *args, fail=""):
            p = subprocess.run([sys.executable, "-B", cli, cmd, root, *map(str, args)],
                               text=True, capture_output=True)
            if fail:
                assert p.returncode and fail in p.stderr, (args, p.stderr)
                return
            assert p.returncode == 0, (args, p.stderr)
            return json.loads(p.stdout)

        run("new", "--template", "flow-test", "--mode", "auto")
        f = load(root/"film.json")
        f["takes"] = {k: dict(f["takes"]["C01"], seconds=2) for k in ("C01","C02")}
        f["shots"] = [dict(s,take=k,src=[0,2]) for s,k in zip(f["shots"],f["takes"])]
        f["captions"] = []
        dump(root/"film.json",f)
        for k,color in (("C01","red"),("C02","white")):
            clip = Path(td)/(k+".mp4")
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",
                            f"color=c=black:s=320x180:r=24:d=1[a];color=c={color}:s=320x180:r=24:d=1[b];"
                            "[a][b]concat=n=2:v=1:a=0","-c:v","libx264","-threads","2",clip],check=True)
            run("ingest",k,clip)
        ledger = load(root/"ledger.json")
        run("dailies","C02","--picture",fail="replacement picture")
        run("dailies","C02","--at",2,fail="outside")
        run("dailies","C02","--at","nan",fail="invalid")
        run("dailies","C02","--against","C02",fail="another")
        run("dailies","../C02",fail="invalid ID")
        original = run("dailies","C02")
        assert original["against"]["take"] == "C01" and original["center"] == 1
        assert any(x["kind"] == "jump" and x["at"] == 1 for x in original["alerts"])
        holds = [a["src"] for a in original["alerts"] if a["kind"]=="hold"]
        assert holds == [[0,1],[1,2]], holds
        assert len(original["contact_times"]) == 9 and len(original["overview_times"]) == 12
        for key in ("overview", "contact", "continuity"):
            assert Path(original[key]).read_bytes().startswith(b"\xff\xd8")
        assert dailies.check(root,f,ledger,"C02") is None
        edge = run("dailies","C01","--at",1.99)
        assert len(edge["contact_times"]) == 9 and edge["contact_times"][-1] < 2
        assert "continuity" not in edge and edge["against"] is None
        review = Path(td)/"notes.json"
        data = load(Path(original["template"]))
        def submit(fail=""):
            dump(review,data)
            return run("dailies","C02","--review",review,fail=fail)

        data["decision"] = "keep"
        submit("record visual evidence")
        data["notes"] = dict(anatomy="No actor",contact="No contact",motion="Hard cut at 1",
                             cast="No cast",style="Black then white flat field")
        data["issues"] = [dict(kind="motion",src=[.9,1.2],note="Hard cut")]
        submit("adapt or revise")
        data["decision"] = "revise"
        data["issues"][0]["src"] = [1,2.01]
        submit("outside")
        data["issues"][0]["src"] = [.9,1.2]
        data["against"]["sha256"] = "0"*64
        submit("stale")
        data["against"] = original["against"]
        verified = submit()
        assert verified["decision"] == "revise"
        assert dailies.check(root,f,ledger,"C02")["issues"] == data["issues"]
        assert load(root/"ledger.json") == ledger
        ledger["media"]["C02"]["picture"] = dict(ledger["media"]["C01"])
        dump(root/"ledger.json",ledger)
        plate = run("dailies","C02","--picture","--at",0)
        assert plate["picture"] and plate["sha256"] != original["sha256"]
        assert plate["contact_times"][0] == 0 and dailies.check(root,f,ledger,"C02",True) is None
        Path(original["source"]).write_bytes(b"changed")
        run("dailies","C02",fail="changed dailies footage")
        print("PASS: jump and hold detection, ordered frames, cut comparisons, visual notes and stale media.")


if __name__ == "__main__":
    main()
