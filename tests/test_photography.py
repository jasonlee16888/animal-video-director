"""Offline A2 stills, motion prompts and review. Requires FFmpeg and ffprobe."""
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
    from project import dump, load

    def run(*args, fail=False):
        result = subprocess.run([sys.executable, "-B", cli, *map(str, args)],
                                capture_output=True, text=True, timeout=30)
        if fail:
            assert result.returncode and "Traceback" not in result.stderr, (args, result)
            return
        assert not result.returncode, (args, result.stderr)
        return json.loads(result.stdout)

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        for mode, idea in (("candid", "手机随手拍猫"), ("wildlife", "自然纪录片，水鸟在河边觅食"),
                           ("cinema", "萌宠超级英雄大片")):
            run("new", root/mode, "--style", "A2", "--idea", idea)
            film = load(root/mode/"film.json")
            assert film["photography"] == mode and film["brief"] == idea, film
        run("new", root/"inferred", "--idea", "观察秋季迁徙", "--photography", "wildlife")
        assert load(root/"inferred"/"film.json")["style"] == "A2"
        run("new", root/"negative", "--style", "A2", "--idea", "不要电影级萌宠写实，手机随手拍")
        assert load(root/"negative"/"film.json")["photography"] == "candid"
        run("new", root/"other", "--style", "B2", "--idea", "海獭",
            "--photography", "cinema", fail=True)

        # Existing sample stays reproducible. Its image is only a local frame-check fixture.
        pilot = root/"pilot"
        run("new", pilot, "--style-pilot", "A2")
        sample = load(pilot/"film.json")
        assert "photography" not in sample
        run("plan", pilot)
        assert not (pilot/"prompts/opening/C01.txt").exists()

        project = root/"custom"
        run("new", project, "--style", "A2", "--idea", "手机随手拍海獭",
            "--photography", "cinema", "--mode", "preview", "--ratio", "16:9")
        path = project/"film.json"
        film = load(path)
        assert film["photography"] == "cinema"
        # Resume a photography project authored before the detailed shot format.
        del film["director"]
        (project/"direction-template.json").unlink()
        image = "assets/start.jpg"
        shutil.copyfile(pilot/sample["takes"]["C01"]["first_frame"], project/image)
        actor = "One adult sea otter with pale cheeks."
        notes = dict(opening="The kelp lies flat on its belly.",
                     setting="Broken reflections near a low headland.",
                     framing="Water level, both forepaws visible.",
                     reaction="The left ear twitches before the gaze shifts.",
                     inertia="The kelp tip trails behind the paw.")
        take = dict(seconds=8, cast=["O"], first_frame=image, realism=notes,
                    prompt="Lift one edge of the kelp towards the nose.")
        shot = dict(id="S", take="T", src=[0, 8], before="resting", action="lift",
                    after="kelp at nose", check="paw grip")
        film.update(world="A sheltered bay.", cast={"O": actor}, takes={"T": take}, shots=[shot])
        stills, videos = set(), set()
        check = ("frame-check", project, "T", "--state", "observed",
                 "--note", "海獭仰躺，海带还在腹部，两只爪子都在画面里。")
        for mode in ("cinema", "candid", "wildlife"):
            film["photography"] = mode
            dump(path, film)
            run("plan", project)
            still = (project/"prompts/opening/T.txt").read_text(encoding="utf-8")
            video = (project/"prompts/T.txt").read_text(encoding="utf-8")
            for phrase in (actor, "16:9", notes["opening"], notes["setting"], notes["framing"]):
                assert phrase in still and phrase in video, (mode, phrase)
            for phrase in (take["prompt"], notes["reaction"], notes["inertia"]):
                assert phrase not in still and phrase in video, (mode, phrase)
            stills.add(still)
            videos.add(video)
            step = run("flow", project)
            assert step["action"] == "prepare" and not step["allow_click"], step
            assert step["spec"]["prompt"] == " ".join(video.split())

            # Same frame, changed profile. A previous observation must not unlock this take.
            hold = ("hold", project, mode, "T", 0, "--model", "offline")
            run(*hold, fail=True)
            run(*check)
            run(*hold)
            run("job", project, mode, "void", "Offline fixture only")
        assert len(stills) == len(videos) == 3
        status = run("status", project)
        assert status["generations"] == status["occupied"] == status["budget"] == 0
        film["photography"] = "invalid"
        dump(path, film)
        run("plan", project, fail=True)
        film["photography"] = "wildlife"
        notes["animal"] = None
        reaction = notes.pop("reaction")
        dump(path, film)
        run("plan", project)
        assert "细微反应" not in (project/"board.md").read_text(encoding="utf-8")
        notes.update(animal="Pale cheeks.", reaction=reaction)
        take["seconds"] = shot["src"][1] = 1
        dump(path, film)
        run("plan", project)
        # A labelled, artificial test fixture must be flagged in the visual review.
        dummy = root/"static.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "color=c=black:s=320x180:r=24:d=1", "-c:v", "libx264", dummy], check=True, timeout=30)
        run("ingest", project, "T", dummy)
        scan = run("dailies", project, "T")
        assert scan["photography"] == "自然纪录片" and scan["review_focus"]
        data = load(Path(scan["template"]))
        assert len(data["notes"]) == 11 and {"setting", "reaction"} <= data["notes"].keys()
        data.update(decision="revise", issues=[dict(kind="reaction", src=[0, 1], note="Black frames")])
        review = root/"review.json"
        for key in data["notes"]:
            data["notes"][key] = "No visible subject in the black test fixture."
        for key in ("setting", "reaction"):
            dump(review, dict(data, notes=dict(data["notes"], **{key: " "})))
            run("dailies", project, "T", "--review", review, fail=True)
        dump(review, data)
        assert run("dailies", project, "T", "--review", review)["decision"] == "revise"
        print("PASS: A2 routing, legacy samples, separate prompts, frame and motion review, zero spend.")


if __name__ == "__main__":
    main()
