"""Offline exercise of independent episodes, actor notes, reference integrity and prompts."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    cli = Path(__file__).resolve().parents[1]/"skills/animal-video-director/scripts/avd.py"
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=cli)
    cli = parser.parse_args().cli.resolve()

    def call(*args, fail=None):
        r = subprocess.run([sys.executable, "-B", cli, *args], text=True, capture_output=True)
        if fail:
            assert r.returncode and fail in r.stderr, (args, r.stderr)
            return
        assert r.returncode == 0, (args, r.stderr)
        return json.loads(r.stdout)

    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))

    def save(path, data):
        path.write_text(json.dumps(data), encoding="utf-8")

    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        prev, sequel = base/"兔子 1", base/"兔子 2"
        call("new", prev, "--template", "flow-test", "--mode", "auto")
        call("budget", prev, "9", "--max-generations", "2")
        call("hold", prev, "t1", "C01", "9", "--model", "offline")
        call("job", prev, "t1", "spent", "synthetic test")
        first = (prev/"film.json").read_bytes()
        role = ("cast-lock", prev, "GREY", "--anchors", "mustard scarf", "--look", "Grey rabbit")
        call(*role, "--image", "../other.png", fail="escapes")
        call(*role, "--delivery", "voice_id=private", fail="public description")
        call(*role, "--activate", fail="before shooting")
        record = call(*role, "--delivery", "soft alto", "--image", "assets/flow-seat-first.jpg")
        call(*role, fail="--replace")
        assert (prev/"film.json").read_bytes() == first
        assert "assets/" not in json.dumps(record) and record["active"] is False
        ref = record["card"]["image"]
        (prev/"cast/episode.md").write_text("secret", encoding="utf-8")
        call("new", sequel, "--cast-from", prev, "--idea", "First snow", "--mode", "auto")
        film = sequel/"film.json"
        f = read(film)
        assert f["style"] == "A1" and f["ratio"] == "16:9"
        assert not any(f[k] for k in ("takes","shots","tracks","captions"))
        assert read(sequel/"ledger.json") == dict(budget=0, jobs={}, media={})
        assert "secret" not in (sequel/"cast/episode.md").read_text(encoding="utf-8")
        assert (sequel/ref).read_bytes() == (prev/ref).read_bytes()
        assert not list((sequel/"assets").iterdir())
        # Exercise cast and voice inheritance in a pre-director sequel.
        del f["director"]
        (sequel/"direction-template.json").unlink()
        f["world"] = "Snow at dawn."
        f["takes"] = {"A":dict(seconds=8,cast=["GREY"],prompt="Sneeze."),
                      "B":dict(seconds=8,cast=["WHITE"],prompt="Wake up.")}
        f["shots"] = [dict(id=k,take=k,src=[0,8],before="sleep",action="blink",
                           after="awake",check="ears") for k in ("A","B")]
        f["captions"] = [dict(start=1, end=2, text="It's snowing", speaker="GREY", direction="joy")]
        save(film, f)
        call("plan", sequel)
        line = read(sequel/"voice-plan.json")[0]
        assert "soft alto" in line["direction"] and "joy" in line["direction"]
        spec = call("flow", sequel)["spec"]
        assert spec["first"] is None and "mustard scarf" in spec["prompt"]
        assert "soft alto" not in spec["prompt"] and ref not in spec["prompt"]
        assert "mustard scarf" not in (sequel/"prompts/B.txt").read_text(encoding="utf-8")
        third = base/"兔子 3"
        call("new", third, "--cast-from", sequel, "--style", "B2", "--ratio", "9:16", "--idea", "Dusk")
        assert read(third/"film.json")["style"] == "B2" and read(third/"film.json")["ratio"] == "9:16"
        assert (third/ref).read_bytes() == (prev/ref).read_bytes()
        call("cast-lock", third, "GREY", "--replace", "--activate", "--anchors", "pink hat")
        assert read(third/"film.json")["cast_lock"]["GREY"]["anchors"] == "pink hat"
        save(film, {k:v for k,v in f.items() if k != "cast_lock"})
        call("plan", sequel, fail="cast lock changed")
        f["cast"]["GREY"] = "Beige rabbit"
        save(film, f)
        call("plan", sequel, fail="cast drift")
        f["cast"]["GREY"] = "Grey rabbit"
        save(film, f)
        (sequel/ref).write_bytes(b"wrong still")
        call("plan", sequel, fail="changed cast reference")
        call("flow", sequel, fail="changed cast reference")
        call("new", base/"bad", "--cast-from", sequel, "--idea", "Dusk", fail="changed cast reference")
        preset = base/"office"
        call("new", preset, "--cast-preset", "hamster", "--idea", "Five minutes")
        ham = read(preset/"film.json")
        assert (preset/ham["cast_lock"]["R"]["image"]).is_file() and not ham["takes"]
        print("PASS: independent episodes, references, cast drift, per-role delivery, office preset.")


if __name__ == "__main__":
    main()
