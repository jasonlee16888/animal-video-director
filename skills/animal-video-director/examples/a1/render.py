#!/usr/bin/env python3
"""Render the original A1 Best Seat short as a silent picture master."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--width", type=int, default=1280,
                        help="16:9 pixel width, multiple of 32")
    parser.add_argument("--threads", type=int, default=min(4, os.cpu_count() or 1))
    parser.add_argument("--samples", type=int, default=2, help="shutter samples, 1–8")
    parser.add_argument("--start", type=int, default=0, help="first frame, inclusive")
    parser.add_argument("--end", type=int, default=240, help="last frame, exclusive")
    args = parser.parse_args()
    if args.width % 32 or not 320 <= args.width <= 3840:
        parser.error("width must be a multiple of 32 from 320 to 3840")
    if not (0 <= args.start < args.end <= 240 and 1 <= args.threads <= 16 and 1 <= args.samples <= 8):
        parser.error("expected 0 <= start < end <= 240, 1–16 threads, 1–8 samples")
    compiler = shutil.which("g++") or shutil.which("clang++")
    if not compiler or not shutil.which("ffmpeg"):
        parser.error("install a C++17 compiler and FFmpeg with libx264")
    out = args.output.expanduser().resolve()
    if out.exists():
        parser.error("choose a new filename to preserve previous takes")
    if out.suffix.lower() != ".mp4":
        parser.error("output must be an MP4 file")
    out.parent.mkdir(parents=True, exist_ok=True)
    height = args.width * 9 // 16
    count = min(args.threads, args.end - args.start)
    frame_bytes = args.width * height * 3
    with TemporaryDirectory(dir=out.parent) as staging:
        exe = Path(staging) / ("theater.exe" if os.name == "nt" else "theater")
        movie = Path(staging) / "silent.mp4"
        source = Path(__file__).resolve().with_name("theater.cpp")
        sp.run([compiler, "-O3", "-ffast-math", "-std=c++17", str(source), "-o", str(exe)], check=True)
        processes = []
        try:
            encoder = sp.Popen([
                "ffmpeg", "-v", "error", "-f", "rawvideo", "-pixel_format", "rgb24",
                "-video_size", f"{args.width}x{height}", "-framerate", "24", "-i", "-",
                "-an", "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-threads", "2",
                "-movflags", "+faststart", str(movie)], stdin=sp.PIPE)
            processes.append(encoder)
            for worker in range(count):
                processes.append(sp.Popen([
                    str(exe), str(args.width), str(args.start + worker),
                    str(args.end), str(count), str(args.samples)], stdout=sp.PIPE))
            for j in range(args.end - args.start):
                worker = processes[1 + j % count]
                frame = worker.stdout.read(frame_bytes)
                if len(frame) != frame_bytes:
                    raise RuntimeError(f"incomplete render at frame {args.start+j}")
                encoder.stdin.write(frame)
                if j % 24 == 0:
                    print(f"frame {args.start+j}/{args.end}", file=sys.stderr, flush=True)
            encoder.stdin.close()
            for proc in processes:
                if proc.wait():
                    raise sp.CalledProcessError(proc.returncode, proc.args)
            os.replace(movie, out)
        finally:
            for proc in processes:
                if proc.poll() is None:
                    proc.kill()
                proc.wait()


if __name__ == "__main__":
    main()
