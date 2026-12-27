"""Exercise the shot book, actual Flow input and offline prompt exports without a browser."""
import argparse
from copy import deepcopy
from html import escape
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
        run("new", root/"draft", "--idea", "旧码头上等船的企鹅")
        assert load(root/"draft/film.json")["director"]["version"] == 1
        project = root/"otter"
        run("new", project, "--template", "director", "--mode", "preview")
        path = project/"film.json"
        film = load(path)
        film["title"] = '海獭 & <script>alert("x")</script>'
        film["takes"]["C01"]["formation"] = dict(
            lead="海獭", group="围观的海鸟", landmark="礁石", phases=[[1,"left","外圈先转向礁石"]])
        dump(path, film)
        run("plan", project)
        book = load(project/"director.json")
        assert "外圈先转向礁石" in book["takes"]["C01"]
        assert "外圈先转向礁石" in book["shots"][0]["motion"]
        assert "开场可见海獭 1 只" in book["shots"][0]["opening"]
        assert "外圈先转向礁石" not in book["takes"]["C02"]
        board = (project/"storyboard.html").read_text(encoding="utf-8")
        assert escape(film["title"]) in board and film["title"] not in board
        assert board.count("data:image/jpeg;base64,") == 2
        assert len(book["shots"]) == len(book["takes"]) == 2
        for shot, card in zip(film["shots"], book["shots"]):
            sid, key, detail = shot["id"], shot["take"], shot["direction"]
            assert sid == card["id"] and key == card["take"]
            assert "image" not in card and len(card["fields"]) == 12
            assert card["purpose"] == detail["purpose"] and card["sound"] == detail["sound"]
            assert card["check"] == shot["check"]
            for folder, field in (("stills", "opening"), ("shots", "motion")):
                text = (project/"prompts"/folder/(sid+".txt")).read_text(encoding="utf-8")
                assert text.strip() == card[field].strip() and escape(text.strip()) in board
            full = (project/"prompts"/(key+".txt")).read_text(encoding="utf-8")
            assert full.strip() == book["takes"][key].strip()
            assert shot["before"] in card["opening"]
            for instruction in (detail["physics"], detail["beats"][-1][2]):
                assert instruction in card["motion"] and instruction in full
                assert instruction not in card["opening"]

        step = run("flow", project)
        assert step["action"] == "prepare" and not step["allow_click"]
        first = step["spec"]["take"]
        assert step["spec"]["prompt"] == " ".join(book["takes"][first].split())
        notes = ("海獭仰浮，两爪抓着腹部的海带，逆光落在头顶。",
                 "海獭头顶、耳朵和一角海带露出水面，远岸在画面上沿。")
        for key, note in zip(film["takes"], notes):
            run("frame-check", project, key, "--state", "observed", "--note", note)
        for target in ("generic", "flow", "json", "i2v"):
            args = ("adapt", project, "--target", target)
            run(*args, "--max-chars", 10, fail=True)
            output = project/"adapters"/(target+".json")
            assert not output.exists(), target
            run(*args)
            package = load(output)
            assert package["target"] == target and len(package["takes"]) == 2
            for take in package["takes"]:
                key = take["take"]
                source = next(s for s in film["shots"] if s["take"] == key)
                assert take["seconds"] == 8 and take["ratio"] == film["ratio"]
                assert source["direction"]["physics"] in take["prompt"], target
                if target == "flow":
                    assert take["prompt"] == " ".join(book["takes"][key].split())
                if target == "json":
                    item, = take["shots"]
                    assert item["id"] == source["id"] and item["src"] == source["src"]
                    assert len(item["fields"]) == 12 and item["opening"] and item["motion"]
                    assert source["direction"]["avoid"] in item["negative_prompt"]

        # A stale export must never mask errors on the second shot during a new plan.
        for problem in ("lens", "placeholder", "gap", "repeat"):
            invalid = deepcopy(film)
            detail = invalid["shots"][1]["direction"]
            if problem == "lens":
                del detail["lens"]
            elif problem == "placeholder":
                detail["setting"] = "同上"
            elif problem == "gap":
                detail["beats"][0][0] = 0.5
            else:
                for beat in detail["beats"]:
                    beat[2] = detail["beats"][0][2]
            dump(path, invalid)
            run("plan", project, fail=True)
            run("adapt", project, "--target", "generic", fail=True)
            run("flow", project, fail=True)

        # Editing physical direction must reach the next quote even before regenerating files.
        change = "海带下缘晚半拍离开水面，落下两滴水，打断胸前的反光。"
        film["shots"][0]["direction"]["physics"] = change
        dump(path, film)
        assert change in run("flow", project)["spec"]["prompt"]
        run("adapt", project, "--target", "i2v", fail=True)

        # One continuous source, two edited shots in reverse order. Local clocks start at
        # zero on both cards, but the second source interval must continue at four seconds.
        early, other = film["shots"]
        late = deepcopy(early)
        early["src"], late["src"] = [0, 4], [4, 8]
        late["id"] = "S03"
        early["after"] = late["before"] = "海带刚滑到鼻尖，两只爪子还在卷边两侧。"
        early["action"] = "海獭两爪一起把海带从肚皮拉到鼻尖。"
        late["action"] = "湿海带掠过双眼，海獭随后松爪转身。"
        early["direction"]["beats"] = [
            [0, 1, "左前爪收紧，在靠近胸口的海带上压出卷痕。"],
            [1, 4, "两爪同时向上拉，海带边缘沿着胸口滑到鼻尖。"]]
        late["direction"]["beats"] = [
            [0, 1.5, "湿海带的卷边掠过眼睛，水珠顺着白须落下。"],
            [1.5, 4, "海獭松开双爪，后脚下划，头顶和两耳留在水面。"]]
        film["shots"] = [late, early, other]
        film["captions"] = []
        dump(path, film)
        run("plan", project)
        book = load(project/"director.json")
        assert len(book["takes"]) == 2 and len(book["shots"]) == 3
        assert book["shots"][0]["id"] == "S03" and "0–1.5s" in book["shots"][0]["motion"]
        source = book["takes"][first]
        assert source.index("素材 0–4s") < source.index("素材 4–8s")
        assert "4–5.5s" in source and "5.5–8s" in source
        assert source.index(early["direction"]["beats"][0][2]) < source.index(late["direction"]["beats"][0][2])
        assert run("flow", project)["spec"]["prompt"] == " ".join(source.split())
        status = run("status", project)
        assert status["generations"] == status["occupied"] == status["budget"] == 0
        print("PASS: 12 shot fields, stills, action, HTML escaping, four handoffs and live prompt parity. Zero spend.")


if __name__ == "__main__":
    main()
