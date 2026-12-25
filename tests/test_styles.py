"""Offline style catalogue, first-frame ratios and custom briefs. Needs ffprobe. No media jobs."""
import argparse
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LOCAL = {"A1", "B2", "B4"}
PORTRAIT = {"A5", "B1"}
TWO = {"A2", "A6"}
WIDE = TWO | {"A3", "A4", "B3", "B5", "B6"}
STUDIES = PORTRAIT | WIDE
SIZES = {"9:16": (720, 1280), "16:9": (1280, 720)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=ROOT/"skills/animal-video-director/scripts/avd.py")
    cli = parser.parse_args().cli.resolve()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(cli.parent))
    import captions
    from looks import LOOKS

    def call(*args):
        r = subprocess.run([sys.executable, "-B", cli, *args], capture_output=True,
                           text=True, timeout=30)
        assert not r.returncode, (args, r.stderr)
        return json.loads(r.stdout)

    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))

    def preview(project, code, key, first, ratio):
        plan = call("plan", project)
        count = 2 if first and code in TWO else 1
        assert plan["takes"] == plan["shots"] == count and plan["seconds"] == 8*count, code
        film = read(project/"film.json")
        assert (film["style"], film["ratio"]) == (code, ratio), (code, ratio)
        prompt = (project/"prompts"/(key+".txt")).read_text(encoding="utf-8")
        assert all(part in prompt.splitlines()[0] for part in (code, ratio)), (code, ratio)
        if code in STUDIES:
            assert LOOKS[code]["look"].strip() in prompt, code
        step = call("flow", project)
        assert step["action"] == "prepare" and not step["allow_click"], step
        spec = step["spec"]
        assert spec["take"] == key and spec["first"] == first, spec
        assert spec["seconds"] == 8 and spec["ratio"] == ratio and spec["outputs"] == 1, spec
        assert spec["prompt"] == " ".join(prompt.split()), code
        status = call("status", project)
        assert status["budget"] == status["occupied"] == status["generations"] == 0, status
        return prompt

    rows = call("styles")
    styles = {row["code"]: row for row in rows}
    assert len(rows) == len(styles) and set(styles) == LOCAL | STUDIES, rows
    assert set(LOOKS) == STUDIES, set(LOOKS)
    assert {code for code, row in styles.items() if row["type"] == "local film"} == LOCAL
    assert {k for k,v in styles.items() if v["type"]=="local animation"} == {"B3","B6"}
    assert sum(v["type"]=="Flow pilot" for v in rows)==7
    assert len({v["sample"] for v in rows})==12
    for code in ("B3","B6"):
        assert Path(styles[code]["renderer"]).is_file()
    cue = dict(start=1, end=2, text="抬头看", accent="抬头")
    for code in styles:
        colors = captions.COLORS[code]
        assert len(colors) == 4 and all(re.fullmatch("[0-9a-fA-F]{6}", c) for c in colors), code
        for size in SIZES.values():
            ass = captions.ass([cue], code, *size)
            assert "Dialogue:" in ass and r"\c&H" in ass and cue["accent"] in ass, (code, size)

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        actions, directions = set(), set()
        for code in sorted(STUDIES):
            project = root/("pilot-"+code)
            ratio = "16:9" if code in WIDE else "9:16"
            assert styles[code]["ratio"] == ratio, code
            frame = Path(styles[code]["frame"])
            assert frame.name == code+".jpg" and frame.is_file(), frame
            data = frame.read_bytes()
            assert data.startswith(b"\xff\xd8\xff"), frame
            size = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                            "-show_entries", "stream=width,height", "-of", "csv=p=0",
                                            frame], text=True, timeout=10)
            width, height = map(int, size.split(","))
            w, h = SIZES[ratio]
            # Allow pixel rounding in the original portrait frames.
            assert abs(width - height*w/h) <= 1, (frame, size, ratio)
            result = call("new", project, "--style-pilot", code, "--mode", "preview")
            assert result["style"] == code, result
            film = read(project/"film.json")
            take = film["takes"]["C01"]
            assert take["first_frame"] == "assets/"+frame.name, code
            assert (project/take["first_frame"]).read_bytes() == data, code
            prompt = preview(project, code, "C01", frame.name, ratio)
            assert film["world"] in prompt and take["prompt"] in prompt, code
            assert all(actor in prompt for actor in film["cast"].values()), code
            if code in TWO:
                assert styles[code]["seconds"] == styles[code]["planned_seconds"] == 16
                assert film["takes"]["C02"]["first_frame"] == "assets/"+code+"-next.jpg"
                assert (project/"assets"/(code+"-next.jpg")).read_bytes().startswith(b"\xff\xd8\xff")
                assert film["shots"][1]["take"] == "C02"
            actions.add(take["prompt"])
            directions.add(LOOKS[code]["look"].strip())
        assert len(actions) == len(directions) == len(STUDIES) and "" not in directions

        # The same user story isolates the visual direction from each example's plot.
        idea = "一只犰狳在天文台打开天窗"
        for code, ratio in product(sorted(styles), SIZES):
            project = root/("custom-"+code+"-"+ratio.replace(":", "x"))
            result = call("new", project, "--style", code, "--idea", idea, "--mode", "preview",
                          "--ratio", ratio)
            film = read(project/"film.json")
            assert result["style"] == film["style"] == code and film["brief"] == idea, code
            assert not any(film[k] for k in ("cast", "world", "takes", "shots", "captions", "tracks")), code
            assert not any((project/"assets").iterdir()), code
            film.update(world="A hilltop observatory.", cast={"Z": "A silver armadillo."},
                        takes={"T": dict(seconds=8, cast=["Z"], prompt="Turn the brass crank.")},
                        shots=[dict(id="S", take="T", src=[0, 8], before="closed skylight",
                                    action="turn crank", after="open skylight", check="visible stars")])
            (project/"film.json").write_text(json.dumps(film, ensure_ascii=False), encoding="utf-8")
            prompt = preview(project, code, "T", None, ratio)
            assert all(s in prompt for s in (film["world"], film["cast"]["Z"], film["takes"]["T"]["prompt"])), code
            assert read(project/"voice-plan.json") == [], code
            board = (project/"board.md").read_text(encoding="utf-8")
            for pilot, art in LOOKS.items():
                from looks import board as example
                preset = example(pilot)
                details = [preset["world"], *preset["cast"].values(), pilot+".jpg"]
                details.extend(c["text"] for c in preset["captions"])
                if "line" in art:
                    details.append(art["line"][3])
                for detail in details:
                    assert detail not in prompt and detail not in board, (code, pilot, detail)
        print("PASS: 12 palettes, 7 wide and 2 portrait pilots, including both 16-second films, 24 independent custom briefs, zero credits.")


if __name__ == "__main__":
    main()
