"""Offline A2 direction, first-frame checks and dailies. Needs FFmpeg and ffprobe."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=Path(__file__).resolve().parents[1] /
                        "skills/animal-video-director/scripts/avd.py")
    cli = parser.parse_args().cli.resolve()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(cli.parent))
    from project import STYLES, dump, load

    def run(*args, fail=False):
        p = subprocess.run([sys.executable, "-B", cli, *map(str, args)],
                           capture_output=True, text=True, timeout=30)
        if fail:
            assert p.returncode == 1 and p.stderr.startswith("AVD:"), (args, p.stdout, p.stderr)
            return
        assert not p.returncode, (args, p.stderr)
        return json.loads(p.stdout)

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        pilot, project = root/"pilot", root/"custom"
        run("new", pilot, "--style-pilot", "A2", "--mode", "preview")
        sample = load(pilot/"film.json")
        assert sample["realism"] == 1
        run("plan", pilot)
        frames = [pilot/sample["takes"][k]["first_frame"] for k in ("C01", "C02")]
        for style in STYLES:
            if style != "A2":
                run("new", root/style, "--style", style, "--idea", "一场雨")
                assert "realism" not in load(root/style/"film.json"), style

        run("new", project, "--style", "A2", "--idea", "海獭用鼻尖碰海带",
            "--mode", "preview", "--ratio", "16:9")
        path = project/"film.json"
        film = load(path)
        # Model a pre-photography project, first without and then with realism v1.
        del film["director"]
        (project/"direction-template.json").unlink()
        film.pop("photography", None)
        assert film.pop("realism") == 1
        first = project/"assets"/"start.jpg"
        shutil.copyfile(frames[0], first)
        take = dict(seconds=2, cast=["O"], first_frame="assets/start.jpg",
                    prompt="The otter touches the kelp edge with its nose.")
        shot = dict(id="S", take="T", src=[0, 2], before="gap", action="lower muzzle",
                    after="nose touches kelp", check="edge bends")
        film.update(world="A sheltered bay at sunset.", cast={"O": "One floating sea otter."},
                    takes={"T": take}, shots=[shot])

        def plan(fail=False):
            dump(path, film)
            run("plan", project, fail=fail)
            if not fail:
                return (project/"prompts/T.txt").read_text(encoding="utf-8")

        # Versionless films keep the original direction.
        assert plan().splitlines()[1].startswith("Live-action wildlife cinematography at animal eye level")
        film["realism"] = 1
        default = plan()
        take["realism"] = dict(staging="observe", animal=None)
        empty = plan()
        assert empty != default and "None" not in empty
        for bad in ("sunny", {"ligth": "sun"}, {"light": "  "}, {"camera": None}, {"staging": "fly"}):
            take["realism"] = bad
            plan(fail=True)

        check = ("frame-check", project, "T", "--state")
        supported = ("supported", "--note", "逆光下两只前爪已抓住海带边缘，叶片搭在腹部。")
        separate = ("separate", "--note", "右后方逆光，鼻尖和海带之间仍有空隙，头可以向下探。")
        details = dict(opening="Leave a gap between nose and kelp.", animal="Keep the pale cheeks.",
                       light="Low sun behind the right shoulder.", camera="Lock the lens at water level.",
                       response="The kelp dimples at contact.", inertia="The free tip settles last.")
        take["realism"] = dict(details, staging="approach")
        prompt = plan()
        assert all(value in prompt for value in details.values()), prompt
        board = (project/"board.md").read_text(encoding="utf-8")
        assert "实拍" in board and details["opening"] in board
        hold = ("hold", project, "fixture", "T", 0, "--model", "offline")
        run(*hold, fail=True)
        run(*check, *supported, fail=True)
        run(*check, *separate)
        # A second, conflicting observation must supersede a prior pass.
        run(*check, *supported, fail=True)
        run(*hold, fail=True)
        run(*check, *separate)
        spec = run("flow", project)["spec"]
        assert spec["first"] == first.name and spec["prompt"] == " ".join(prompt.split())
        run(*hold)
        run("job", project, "fixture", "void", "Offline test only")

        # Invalidate each input independently, including replacement under the same filename.
        retry = ("hold", project, "retry", "T", 0, "--model", "offline")
        take["prompt"] += " The otter blinks."
        plan()
        run(*retry, fail=True)
        run(*check, *separate)
        shutil.copyfile(frames[1], first)
        run(*retry, fail=True)
        shutil.copyfile(frames[0], first)
        run(*check, *separate)
        run(*retry)
        run("job", project, "retry", "void", "Offline test only")
        assert run("status", project)["occupied"] == 0

        # A deliberately frozen test clip supplies a visible problem for review.
        clip = root/"still.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-loop", "1", "-i", first, "-t", "2",
                        "-vf", "scale=320:180", "-r", "24", "-c:v", "libx264", "-threads", "2",
                        clip], check=True, timeout=30)
        run("ingest", project, "T", clip)
        data = load(Path(run("dailies", project, "T")["template"]))
        notes = dict(anatomy="两只前爪", contact="爪贴海带", motion="全程静止", cast="单只海獭",
                     style="水面实景质感", light="右后方逆光", camera="机位固定",
                     response="水面无变化", inertia="海带末端没有回落")
        assert set(data["notes"]) == set(notes)
        step = run("flow-watch", project, "T", "keep", "--at", 1, "--note", "海獭浮在水面")
        assert step["action"] == "recheck" and not step["allow_click"], step
        review = root/"review.json"
        submit = ("dailies", project, "T", "--review", review)
        for field in ("light", "camera", "response", "inertia"):
            incomplete = notes.copy()
            del incomplete[field]
            dump(review, dict(data, decision="keep", notes=incomplete))
            run(*submit, fail=True)
        assert run("flow", project)["action"] == "recheck"
        issue = dict(kind="inertia", src=[1, 2], note=notes["inertia"])
        dump(review, dict(data, decision="revise", notes=notes, issues=[issue]))
        assert run(*submit)["issues"] == [issue]
        assert run("flow", project)["action"] == "revise"

        # Replan for the paw contact already visible in the same image.
        take["realism"] = dict(staging="carry")
        plan()
        run(*check, *supported)
        print("PASS: A2 direction, legacy compatibility, first-frame checks and nine-field review.")


if __name__ == "__main__":
    main()
