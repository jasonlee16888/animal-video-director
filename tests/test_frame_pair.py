"""Offline pair review and optional native sound. Uses only bundled fixtures in a temporary project."""
import argparse
import hashlib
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

    def run(*args, fail=None):
        r = subprocess.run([sys.executable, "-B", cli, *map(str, args)], capture_output=True,
                           text=True, timeout=35)
        if fail:
            assert r.returncode and fail in r.stderr and "Traceback" not in r.stderr, (args,r.stderr)
            return
        assert not r.returncode, (args,r.stderr)
        return json.loads(r.stdout)

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)/"otter"
        run("new", root, "--template", "director", "--mode", "preview")
        film = root/"film.json"
        data = json.loads(film.read_text(encoding="utf-8"))
        save = lambda: film.write_text(json.dumps(data),encoding="utf-8")
        key = run("flow",root)["spec"]["take"]
        t = data["takes"][key]
        first = t["first_frame"]
        last = next(v["first_frame"] for k,v in data["takes"].items() if k != key)
        before = run("flow",root)["spec"]
        assert "请输出无声画面" in before["prompt"] and not before.get("last")
        t["last_frame"] = last
        del t["first_frame"]
        save()
        run("flow",root,fail="requires first_frame")
        t["first_frame"] = first
        for bad, message in [(first,"distinct filenames"),("../outside.png","escapes"),
                             ("assets/missing.png","local JPEG")]:
            t["last_frame"] = bad
            save()
            run("flow",root,fail=message)
        copy = root/"assets"/"copy.jpg"
        copy.write_bytes((root/first).read_bytes())
        t["last_frame"] = "assets/copy.jpg"
        save()
        run("flow",root,fail="identical")
        copy.write_bytes(b"damaged")
        run("flow",root,fail="AVD:")
        t["last_frame"] = last
        for value in ["", False, "A\nB"]:
            t["native_ambience"] = value
            save()
            run("plan",root,fail="native_ambience")
        t["native_ambience"] = sound = "海面拍岸声和近处的水滴"
        save()
        run("plan",root)
        step = run("flow",root)
        spec = step["spec"]
        assert spec["first"] == Path(first).name and spec["last"] == Path(last).name
        assert step["pair_check"]["order"] == ["Start","End"]
        assert spec["last_image_sha256"] == hashlib.sha256((root/last).read_bytes()).hexdigest()
        assert sound in spec["prompt"] and "请输出无声画面" not in spec["prompt"]
        shot = json.loads((root/"director.json").read_text(encoding="utf-8"))["shots"][0]
        assert shot["last_frame"] == last and shot["native_ambience"] == sound
        assert sound in shot["motion"] and sound not in shot["opening"]
        run("frame-check",root,key,"--state","observed","--note","海獭的双爪搭在腹部的海带上。")
        for other in data["takes"]:
            if other != key:
                run("frame-check",root,other,"--state","observed","--note","水面仅露出两只小圆耳和卷边。")
        run("budget",root,10,"--max-generations",1)
        quote = root/"quote.json"

        def refresh():
            current = run("flow",root)["spec"]
            quote.write_text(json.dumps(dict(spec=current, model="Fixture", credits=10, ready=True)))
            return current

        refresh()
        arm = ("flow-arm",root,"job1",quote,"--model","Fixture","--limit",10)
        pair = ("flow-pair",root,key,"--support","两张图都能辨认同一片海带。",
                "--camera","都从水面侧前方取景。","--scale","岸线在画面上沿，海獭头宽一致。")
        run(*arm,fail="flow-pair")
        run("adapt",root,"--target","i2v",fail="flow-pair")
        run(*pair[:-1],"",fail="--scale")
        run(*pair)
        run(*pair,"--decision","revise")
        run(*arm,fail="flow-pair")
        record = run(*pair)
        assert record["decision"] == "match"
        for target in ["generic","json","flow","i2v"]:
            run("adapt",root,"--target",target)
            item = json.loads((root/"adapters"/(target+".json")).read_text(encoding="utf-8"))["takes"][0]
            assert item["last_image_sha256"] == spec["last_image_sha256"]
        # Same filename and dimensions, different bytes. Even a fresh quote needs a new visual review.
        for file in (root/first, root/last):
            original = file.read_bytes()
            file.write_bytes(original+b"changed")
            run(*arm,fail="stale")
            refresh()
            run(*arm,fail="flow-pair")
            file.write_bytes(original)
            refresh()
        t["native_ambience"] += "与海风"
        save()
        refresh()
        run(*arm,fail="flow-pair")
        run(*pair)
        run(*arm,fail="opening")
        run("frame-check",root,key,"--state","observed","--note","海獭的双爪搭在腹部的海带上。")
        assert run("status",root)["occupied"] == 0
        ticket = run(*arm)
        assert ticket["spec"]["last_image_sha256"] == spec["last_image_sha256"]
        assert ticket["action"] == "submit-once"
        run(*arm,fail="recover")
        print("PASS: paired references, sound direction, stale image and prompt guards, offline one-shot ticket.")


if __name__=="__main__":
    main()
