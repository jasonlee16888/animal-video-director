#!/usr/bin/env bash
# Render to a new destination. No browser, network, fonts or key needed.
set -euo pipefail
if (( $#<1 || $#>4 ));then echo "usage: bash render.sh OUTPUT.mp4 [width] [fps] [duration_seconds]" >&2;exit 2;fi
out=$1; width=${2:-1600}; fps=${3:-24}; duration=${4:-20}
if [[ ! $width =~ ^[1-9][0-9]{2,3}$ || ! $fps =~ ^[1-9][0-9]?$ || ! $duration =~ ^[0-9]+([.][0-9]+)?$ ]];then echo "Invalid format" >&2;exit 2;fi
if (( width%32 || width<320 || width>3840 || fps>60 ));then echo "Width must be 320..3840 in steps of 32, FPS 1..60" >&2;exit 2;fi
if ! LC_ALL=C awk -v s="$duration" -v rate="$fps" 'BEGIN { exit !(s > 0 && s <= 20 && rate*s >= 0.5) }'; then
  echo "Duration must round to at least one frame, up to 20 seconds" >&2;exit 2
fi
if [[ -z $out ]];then echo "An output filename is required" >&2;exit 2;fi
if [[ $out != /* ]];then out=$PWD/$out;fi
if [[ -e $out || -L $out ]];then echo "Choose a new filename: $out" >&2;exit 1;fi
src=$(cd "$(dirname "$0")" && pwd)
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
if command -v pkg-config >/dev/null && pkg-config --exists cairo;then
  read -ra libs <<< "$(pkg-config --libs cairo)"
elif [[ $(uname -s) == Linux ]];then
  libs=("-l:libcairo.so.2")
else
  libs=("-lcairo")
fi
"${CXX:-c++}" -std=c++17 -O3 "$src/orchard.cpp" -o "$build/orchard" "${libs[@]}"
"$build/orchard" "$width" "$fps" "$duration" | ffmpeg -loglevel error -nostdin -f rawvideo -pix_fmt bgra -video_size "${width}x$(( width*9/16 ))" -framerate "$fps" -i - -an -c:v libx264 -crf 17 -preset veryfast -threads 1 -filter_threads 1 -pix_fmt yuv420p -movflags +faststart -n "$build/result.mp4"
mkdir -p "$(dirname "$out")"
cp -n "$build/result.mp4" "$out"
