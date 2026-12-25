"""Exercise the dubbing CLI offline using an existing room track as the voice fixture."""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/animal-video-director"
SOURCE = ROOT / "media/a1-zh.mp4"
STEM = SKILL / "examples/a1/room.m4a"


def stream_hash(path, stream):
    # Compare compressed picture packets and decoded audio, ignoring container metadata.
    codec = ["-c:v", "copy"] if stream == "v" else ["-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
    return subprocess.check_output([
        "ffmpeg", "-v", "error", "-xerror", "-i", path, "-map", f"0:{stream}:0",
        *codec, "-f", "hash", "-hash", "sha256", "-"
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=SKILL / "scripts/dub.py")
    cli = parser.parse_args().cli.resolve()

    def dub(folder, *options, reject=False):
        result = subprocess.run(
            [sys.executable, "-B", cli, SOURCE, folder, "--voice", STEM, *options],
            capture_output=True, text=True
        )
        assert (result.returncode != 0) == reject, (options, result.stderr, result.stdout)

    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "配音 v1"
        # Both fixtures last exactly ten seconds. Exercise both sides of the 50 ms allowance.
        dub(output, "--at", "0.04")
        film = output / "dubbed.mp4"
        assert stream_hash(film, "v") == stream_hash(SOURCE, "v"), "picture stream changed"
        assert stream_hash(film, "a") != stream_hash(SOURCE, "a"), "mix unchanged"
        previous = film.read_bytes()
        dub(output, reject=True)
        assert film.read_bytes() == previous, "previous export overwritten"
        late = Path(tmp) / "late"
        dub(late, "--at", "0.06", reject=True)
        assert not late.exists(), "rejected mix left a partial export"
    print("PASS: picture preserved, audio changed, overwrite and overrun rejected.")


if __name__ == "__main__":
    main()
