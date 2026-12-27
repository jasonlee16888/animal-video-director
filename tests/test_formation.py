"""Check a planned turn against observations, with no generation or image inference."""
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
    import formation
    from project import dump, load

    plan = dict(lead="黑白边牧", group="羊群", landmark="栏门",
                phases=[[1, "right", "外排先动"], [1, "right", "后排跟进"]])
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder)
        root = p/"test"
        def run(command, *args, fail=""):
            result = subprocess.run([sys.executable, "-B", cli, command, root, *args],
                                    capture_output=True, text=True)
            if fail:
                assert result.returncode and fail in result.stderr, result
            else:
                assert result.returncode == 0, result.stderr
                return json.loads(result.stdout)
        def stage(*args, **kwargs):
            return run("formation", "C01", "--plan", p/"plan.json", *args, **kwargs)
        run("new", "--template", "flow-test")
        dump(p/"plan.json", plan)
        assert "外排先动" in stage()["prompt"]
        run("formation", "C01", fail="--plan")
        film = load(root/"film.json")
        film["takes"]["C01"]["formation"] = dict(reversed(list(plan.items())))
        dump(root/"film.json", film)
        assert run("formation", "C01")["plan_sha256"] == stage()["plan_sha256"]
        run("plan")
        assert "外排先动" in (root/"prompts/C01.txt").read_text(encoding="utf-8")
        stage("--observed", p/"notes.json", fail="ingest")
        clip = p/"take.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=160x90:r=25:d=8",
                        "-c:v", "libx264", "-threads", "2", clip], check=True)
        run("ingest", "C01", clip)
        before = [load(root/file) for file in ("ledger.json", "film.json")]
        # The silhouette pass is optional and cannot clear or reject a shot.
        scan = dict(box=[0,0,1,1],contrast="bright",level=128,min_area=16,max_count=0,min_frames=3)
        dump(p/"scan.json", scan)
        stats = stage("--scan", p/"scan.json")["scan"]
        assert stats["alerts"] and Path(stats["pages"][0]["sheet"]).exists()
        dump(p/"scan.json",dict(scan,box=[1,0,0,1]))
        stage("--scan",p/"scan.json",fail="undersized")
        from silhouettes import components
        gray = bytes([0,0,255,0, 0,0,255,0, 255,255,255,255])
        assert components(gray,4,[0,0,4,3],True,31,2) == 2
        assert components(gray,4,[0,0,4,3],True,31,3) == 1
        assert components(gray,4,[0,0,3,3],False,200,5) == 1
        brief = stage()
        data = load(Path(brief["template"]))
        assert brief["frame_count"] == 200
        data["rows"] = [
            dict(frames=[0, 50], phase=1, count=1, direction="right"),
            dict(frames=[50, 75], phase=1, count=2, direction="right"),
            dict(frames=[75, 120], phase=2, count=1, direction="right"),
            dict(frames=[120, 200], phase=2, count=1, direction="left", fault=["anatomy", "角滑落"])]
        def report(**kwargs):
            dump(p/"notes.json", data)
            return stage("--observed", p/"notes.json", **kwargs)
        result = report()
        assert run("formation", "C01", "--observed", p/"notes.json") == result
        assert [span["frames"] for span in result["candidates"]] == [[0, 50], [75, 120]]
        assert [row["kind"] for row in result["issues"]] == ["cast", "motion", "anatomy"]
        assert result["issues"][0]["src"] == [2, 3]
        assert result["review_decision"] is None and not result["missing_phases"]
        data["rows"][2]["count"] = None
        assert report()["missing_phases"] == [2]
        data["rows"][1]["frames"][0] += 1
        report(fail="without gaps")
        dump(p/"plan.json", dict(plan, landmark="左门"))
        report(fail="stale observations")
        assert before == [load(root/file) for file in ("ledger.json", "film.json")]
        rows = [dict(frames=[0, 2], phase=2, count=1, direction="right")]
        gaps = formation.compare(plan, rows, [0, .01, .22], .22, [])
        assert gaps["missing_phases"] == [1, 2] and not gaps["candidates"]
        rows[0]["phase"] = 1
        prior = [dict(kind="style", src=[.15,.18], note="changed light")]
        assert formation.compare(plan, rows, [0, .01, .22], .22, prior)["candidates"][0]["frames"] == [0, 1]
    print("formation checks passed")


if __name__ == "__main__":
    main()
