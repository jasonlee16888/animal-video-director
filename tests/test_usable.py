"""Offline review ranges, decoded-frame contact strips, edit points and sound markers."""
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
    import usable
    from project import dump, load

    # A very short defect lies inside the long second frame, not at either timestamp.
    vfr = [0, .02, .25, .28, .61, .7, 1]
    spans = usable.ranges(vfr, 1, [{"src": [.31, .61]}, {"src": [.11, .12]}])
    assert [s["frames"] for s in spans["excluded"]] == [[1, 2], [3, 4]]
    assert [s["frames"] for s in spans["candidates"]] == [[0, 1], [2, 3], [4, 6]]
    assert usable.ranges(vfr, .6, [])["considered_frames"] == 3
    assert usable.ranges(vfr, 1, [{"src": [0, 1]}])["candidates"] == []
    assert usable.ranges(vfr, 1, [{"src": [.02, .0200001]}])["excluded"][0]["frames"] == [1, 2]
    assert dailies._sweep(241, True) == list(range(241))
    for length in (241, 300, 2400):
        sample = dailies._sweep(length, False)
        assert len(set(sample)) == 240 and sample[0] == 0 and sample[-1] == length-1

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)/"审片"

        def run(cmd, *args, fail=""):
            p = subprocess.run([sys.executable, "-B", cli, cmd, root, *map(str, args)],
                               capture_output=True, text=True)
            if fail:
                assert p.returncode and fail in p.stderr, (args, p.stderr)
                return
            assert not p.returncode, (args, p.stderr)
            return json.loads(p.stdout)

        def inspect(*args, **kwargs):
            return run("dailies", "C02", *args, **kwargs)

        run("new", "--template", "flow-test", "--mode", "auto")
        film = load(root/"film.json")
        film["fps"] = 30  # Source frame numbers must still use 24 fps for C02.
        film["takes"] = {k: dict(film["takes"]["C01"], seconds=8) for k in ("C01", "C02")}
        film["shots"] = [dict(s, take=k, src=[0, 8]) for s, k in zip(film["shots"], film["takes"])]
        film["captions"] = []
        dump(root/"film.json", film)
        for key, rate in (("C01", 32), ("C02", 24)):
            clip = Path(td)/(key+".mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                            f"testsrc2=s=160x90:r={rate}:d=8", "-c:v", "libx264", "-threads", "2", clip],
                           check=True)
            run("ingest", key, clip)
        limited = run("dailies", "C01")
        assert limited["strip_coverage"] == dict(all_frames=False, sampled=240, total=256)
        assert limited["contact_strips"][-1]["frame_numbers"][-1] == 255
        dense = run("dailies", "C01", "--dense")
        assert dense["strip_coverage"] == dict(all_frames=True, sampled=256, total=256)
        assert [n for s in dense["contact_strips"] for n in s["frame_numbers"]] == list(range(256))
        scan = inspect("--at", "3.166667")
        assert scan["contact_frames"][4] == 76 and scan["center"] == 3.166667
        assert scan["strip_coverage"]["all_frames"]
        assert scan["contact_strips"][3]["frame_numbers"] == list(range(60, 80))
        for page in scan["contact_strips"]:
            assert len(page["frame_numbers"]) == len(page["times"])
            assert Path(page["sheet"]).read_bytes().startswith(b"\xff\xd8")
        inspect("--usable", fail="--review")
        inspect("--min-seconds", 1, fail="require --usable")
        inspect("--usable", "--min-frames", 0, fail="--min-frames")
        inspect("--usable", "--min-seconds", "nan", fail="invalid minimum")
        inspect("--usable", "--edge-frames", -1, fail="--edge-frames")
        inspect("--usable", "--against", "C01", fail="separately")

        notes = Path(td)/"review.json"
        data = load(Path(scan["template"]))
        data.update(decision="revise", notes={k: "Fixture for "+k for k in data["notes"]},
                    issues=[dict(kind="anatomy", src=[1.291667, 3.166667], note="Missing support"),
                            dict(kind="motion", src=[0, .666667], note="Still"),
                            dict(kind="contact", src=[1.3, 1.31], note="Nested defect")])
        dump(notes, data)
        inspect("--review", notes)
        run("flow-watch", "C02", "adapt", "--at", 3.17, "--event", "high=7",
            "--event", "hidden=2", "--note", "Use the late rise")
        ledger = load(root/"ledger.json")
        result = inspect("--usable", "--min-frames", 52)
        assert load(Path(result["report"])) == result
        assert result["review_decision"] == "revise" and "decision" not in result
        assert [s["frames"] for s in result["excluded"]] == [[0, 16], [31, 76]]
        assert result["excluded"][1]["issue_indices"] == [0, 2]
        assert len(result["candidates"]) == 1
        span = result["candidates"][0]
        assert span["src"] == [3.166667, 8] and span["frames"] == [76, 192]
        assert span["frame_count"] == 116 and span["seconds"] == 4.833333
        assert span["markers"] == [dict(event=None, at=3.17, frame=76, frame_offset=0, offset=.003333),
                                    dict(event="high", at=7, frame=168, frame_offset=92, offset=3.833333)]
        edge = result["boundaries"][-1]
        assert edge["frame"] == 76 and edge["frames"] == [72, 80]
        assert edge["excluded_frames"] == [72, 73, 74, 75]
        assert edge["sheets"] and all(Path(p).is_file() for p in edge["sheets"])
        assert not inspect("--usable", "--min-seconds", 5)["candidates"]
        assert load(root/"ledger.json") == ledger and load(root/"film.json") == film
        assert dailies.check(root, film, ledger, "C02")["decision"] == "revise"

        data.update(decision="adapt", issues=[dict(kind="contact", src=[1.08, 6.1], note="Partial frames"),
                                              dict(kind="anatomy", src=[6.1, 8], note="Floating")])
        dump(notes, data)
        inspect("--review", notes)
        result = inspect("--usable", "--edge-frames", 2)
        assert [s["frames"] for s in result["excluded"]] == [[25, 192]]
        assert [s["frames"] for s in result["candidates"]] == [[0, 25]]
        assert result["boundaries"][-1]["frames"] == [190, 192]
        assert not result["candidates"][0]["markers"]

        ledger["media"]["C02"]["picture"] = dict(ledger["media"]["C01"])
        dump(root/"ledger.json", ledger)
        inspect("--picture", "--usable", fail="--review")
        plate = inspect("--picture")
        pic = load(Path(plate["template"]))
        pic.update(decision="keep", notes=data["notes"])
        dump(notes, pic)
        inspect("--picture", "--review", notes)
        result = inspect("--picture", "--usable")
        assert result["picture"] and not result["boundaries"] and not result["edge_strips"]
        assert result["candidates"][0]["frames"] == [0, 256] and not result["candidates"][0]["markers"]
        ledger["media"]["C01"]["picture"] = dict(ledger["media"]["C02"])
        dump(root/"ledger.json", ledger)
        inspect("--usable", fail="previous take changed")
        Path(scan["source"]).write_bytes(b"changed")
        inspect("--usable", fail="changed dailies footage")
        print("PASS: current visual evidence, dense strips, source PTS, excluded frames, edges and cue offsets.")


if __name__ == "__main__":
    main()
