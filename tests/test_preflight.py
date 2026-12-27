"""Offline CLI regression for opening rehearsal and the separate story review.

Review answers are test fixtures. Flow is queried for its next step only.
"""
import argparse
from html import unescape
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=Path(__file__).resolve().parents[1] /
                        "skills/animal-video-director/scripts/avd.py")
    cli = parser.parse_args().cli.resolve()

    def run(*args, fail=None):
        proc = subprocess.run([sys.executable, "-B", cli, *args], capture_output=True,
                              text=True, encoding="utf-8", timeout=30)
        if fail:
            assert proc.returncode and fail in proc.stderr and "Traceback" not in proc.stderr, (
                args, proc.stderr)
            return
        assert not proc.returncode, (args, proc.stderr)
        return json.loads(proc.stdout)

    with tempfile.TemporaryDirectory() as tmp:
        old, project = Path(tmp)/"legacy", Path(tmp)/"rehearsal"
        run("new", old, "--template", "director", "--mode", "preview")
        run("plan", old)
        originals = [old/"film.json", old/"prompts/C01.txt", old/"storyboard.html"]
        before = [path.read_bytes() for path in originals]
        diagnostic = run("preflight", old)
        assert diagnostic["state"] == "diagnostic" and not diagnostic["required"]
        assert [path.read_bytes() for path in originals] == before
        assert not (old/"preflight-form.json").exists()
        assert run("flow", old)["action"] == "prepare"

        # Use just the first eight seconds of the bundled exercise, without speech.
        brief = "海獭用海带遮脸。8 秒，16:9，无配音无字幕。"
        run("new", project, "--story", "--idea", brief, "--style", "A2", "--ratio", "16:9",
            "--mode", "preview", "--speech-mode", "wordless", "--no-subtitles")
        path = project/"film.json"
        ledger = read(project/"ledger.json")
        f, sample = read(path), read(old/"film.json")
        assert f["brief"] == brief and f["ratio"] == f["story"]["target_ratio"] == "16:9"
        assert f["subtitles"] is False and f["speech"] == "wordless"
        assert f["preflight"] == read(project/"preflight-template.json")
        shot, take = sample["shots"][0], sample["takes"]["C01"]
        image = take.pop("first_frame")
        reference = project/image
        shutil.copyfile(old/image, reference)
        shot["screen"] = "快门连响两次，海獭扣住海带拉过脸，水面只露出两只耳朵。"
        shot["direction"].update(image=image, sound="快门连响两次，最后只听见海浪声。")
        f.update(cast=sample["cast"], world=sample["world"], director=sample["director"],
                 takes={"C01": take}, shots=[shot])
        f["director"]["sound"] = "海水声从头到尾，第二次快门之后没有其他声音。"
        f["story"].update(goal="看清海獭主动遮脸", hook="爪子扣紧", payoff="水面露出耳朵",
                          sound="水声与快门", target_seconds=8)
        spec = f["preflight"]
        spec.update(options=[dict(opening="海獭仰浮", action="拉海带遮脸", risk="看不清抓握"),
                             dict(opening="海獭侧身", action="潜入水中", risk="像顺水漂走")],
                    choice=1, why="保留爪子抓握的过程", question="它抓紧海带做什么？",
                    proof="卷边挡住眼睛", hook=dict(shot="S01", beat=2),
                    peak=dict(shot="S01", beat=3), reaction=dict(shot="S01", beat=5))
        write(path, f)
        result = run("plan", project)
        assert result["story"] == result["preflight"] == "unread" and not result["issues"], result
        assert read(project/"story-check.json")["delivery"] == dict(
            voice=False, subtitles=False, ambience=True)
        marks = read(project/"preflight-check.json")["marks"]
        beats = shot["direction"]["beats"]
        assert marks["hook"]["end"] <= 3 < marks["peak"]["end"]
        opening = (project/"opening.txt").read_text(encoding="utf-8")
        silent = (project/"silent.txt").read_text(encoding="utf-8")
        # A beat that begins before three seconds but ends later must stay hidden.
        assert [text in opening for _, _, text in beats] == [True, True, False, False, False]
        assert all(text in silent for _, _, text in beats)
        assert all(text not in opening + silent for text in (brief, spec["question"], shot["screen"]))
        board = project/"storyboard.html"
        data = re.search(r'data-plan="([^"]+)"', board.read_text(encoding="utf-8"))
        assert data
        player = json.loads(unescape(data[1]))
        assert player["opening"] == 3 and player["total"] == 8 and not player["cues"]
        assert player["peak"] == marks["peak"]["start"] and player["shots"][0]["beats"] == beats

        def blocked(action, state):
            step = run("flow", project)
            assert step["action"] == action and step["state"] == state, step
            assert step["allow_click"] is False

        blocked("story-review", "unread")
        reading = read(project/"reading-form.json")
        reading.update(method="self", goal="海獭躲镜头", change="把海带拉过脸",
                       ending="只见耳朵", verdict="pass")
        write(project/"reading.json", reading)
        assert run("story", project, "--review", project/"reading.json")["state"] == "pass"
        blocked("preflight", "unread")
        answer = read(project/"preflight-form.json")
        answer.update(method="self", first="海獭扣紧海带", interest="它要拉海带去哪儿？",
                      turn="卷边盖住眼睛", verdict="revise")
        review = project/"answer.json"
        write(review, answer)
        run("preflight", project, "--review", review, fail="gap")
        answer.update(gap="第二拍没看清爪子")
        write(review, answer)
        assert run("preflight", project, "--review", review)["state"] == "revise"
        blocked("preflight", "revise")
        answer.update(verdict="pass")
        write(review, answer)
        run("preflight", project, "--review", review, fail="gap")
        answer.update(gap="")
        write(review, answer)
        assert run("preflight", project, "--review", review)["state"] == "pass"
        assert run("plan", project)["preflight"] == "pass"
        ready = run("flow", project)
        assert ready["action"] == "prepare" and ready["allow_click"] is False

        # Replacing an illustration under the same name invalidates only the rehearsal.
        board.unlink()
        blocked("preflight", "fix")
        assert run("plan", project)["preflight"] == "pass"
        shutil.copyfile(old/sample["takes"]["C02"]["first_frame"], reference)
        blocked("preflight", "fix")
        result = run("plan", project)
        assert result["story"] == "pass" and result["preflight"] == "stale"
        blocked("preflight", "stale")
        run("preflight", project, "--review", review, fail="stale")
        shot["screen"] += "耳朵旁有水纹。"
        write(path, f)
        blocked("story-review", "stale")

        # Isolate structural failures from the two pending reviews.
        write(path, dict(f, ratio="9:16"))
        mismatch = run("story", project)
        assert mismatch["state"] == "fix" and any("target_ratio" in i for i in mismatch["issues"])
        spec["hook"]["beat"] = 3
        write(path, f)
        assert run("plan", project)["preflight"] == "fix"
        spec["hook"]["beat"] = 2
        shot["edit_src"] = [0, 7]
        f["story"]["target_seconds"] = 7
        write(path, f)
        trimmed = run("plan", project)
        assert trimmed["preflight"] == "fix" and any("reaction" in i for i in trimmed["issues"])
        assert beats[-1][2] not in (project/"silent.txt").read_text(encoding="utf-8")

        # Pair metadata is optional. Only the human line belongs in the recording queue.
        del shot["edit_src"]
        f["story"]["target_seconds"] = 8
        f.update(subtitles=True, speech="dialogue")
        f["cast"]["B"] = "另一只小海獭，左耳毛色深，喉咙有白斑。"
        take["cast"].append("B")
        beats[2][2] = "海獭举起一片卷边的海带，靠近鼻尖。"
        beats[3][2] = "白斑小海獭跟着举起它自己的海带。"
        f["captions"] = [
            dict(start=2.2, end=3.8, speaker="B", text="我也要", spoken=False),
            dict(start=5.2, end=6.6, speaker="N", text="看这边。", mouth=dict(
                route="offscreen", evidence="摄影师始终在画外，只见两只海獭。"))]
        scene = dict(situation="模仿", action=dict(actor="O", shot="S01", beat=3),
                     reply=dict(actor="B", shot="S01", beat=4), sound="两声水响")
        spec["duo"] = dict(cast=["O","B"], calls_only=["O","B"], scenes=[scene])
        write(path, f)
        result = run("plan", project)
        assert not result["issues"], result
        assert [v["speaker"] for v in read(project/"voice-plan.json")] == ["N"]
        player = json.loads(unescape(re.search(r'data-plan="([^"]+)"', board.read_text(encoding="utf-8"))[1]))
        assert player["pairs"] == [[2.6, 6]] and len(player["cues"]) == 2
        assert 'id="rv-pair"' in board.read_text(encoding="utf-8")
        assert "两声水响" in (project/"board.md").read_text(encoding="utf-8")
        del f["captions"][0]["spoken"]
        write(path, f)
        assert any("spoken=false" in i for i in run("plan", project)["issues"])
        f["captions"][0]["spoken"] = False
        for key, value, expected in [("actor","O","cast"), ("beat",2,"顺序"), ("beat",9,"保留")]:
            scene["reply"] = dict(actor="B", shot="S01", beat=4)
            scene["reply"][key] = value
            write(path, f)
            assert any(expected in i for i in run("plan", project)["issues"])
        assert read(project/"ledger.json") == ledger
        print("PASS: legacy diagnostics, opening isolation, review gates, stale drafts and edit checks.")


if __name__ == "__main__":
    main()
