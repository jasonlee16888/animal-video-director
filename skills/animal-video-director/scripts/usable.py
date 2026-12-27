"""Source frame ranges for an editor. Only the recorded visual issues exclude frames."""
from bisect import bisect_left, bisect_right
from fractions import Fraction
import json

from project import need, run


def clock(path, duration):
    """Decode presentation timestamps. Do not infer source frames from the delivery fps."""
    data = json.loads(run([
        "ffprobe", "-v", "error", "-threads", "2", "-protocol_whitelist", "file,pipe",
        "-select_streams", "v:0", "-show_entries",
        "stream=time_base,duration_ts:frame=best_effort_timestamp,duration,pkt_duration",
        "-of", "json", path]).stdout)
    stream, frames = data["streams"][0], data["frames"]
    need(frames and all("best_effort_timestamp" in x for x in frames),
         "missing frame timestamps, inspect the original before selecting ranges")
    base = Fraction(stream["time_base"])
    ticks = [int(x["best_effort_timestamp"]) for x in frames]
    times = [float((t - ticks[0]) * base) for t in ticks]
    tail = frames[-1].get("duration") or frames[-1].get("pkt_duration")
    if stream.get("duration_ts"):
        end = float(int(stream["duration_ts"]) * base)
    elif tail:
        end = float((ticks[-1] - ticks[0] + int(tail)) * base)
    else:
        end = duration
    times.append(end)
    need(all(round(a, 6) < round(b, 6) for a, b in zip(times, times[1:])),
         "ambiguous source timestamps, verify presentation order and duration")
    return times


def _snap(times, t):
    """Accept the exact timestamp or its six-decimal scan representation at a frame edge."""
    i = bisect_left(times, t)
    for j in (i, i - 1):
        if 0 <= j < len(times) and t == round(times[j], 6):
            return times[j]
    return t


def _span(times, first, stop):
    return dict(frames=[first, stop], frame_count=stop - first,
                src=[round(times[first], 6), round(times[stop], 6)],
                seconds=round(times[stop] - times[first], 6))


def _markers(times, first, stop, observed):
    if not observed:
        return []
    events = [(None, observed["at"]), *observed.get("events", {}).items()]
    marks = []
    for name, at in sorted(events, key=lambda item: item[1]):
        t = _snap(times, at)
        if times[first] <= t < times[stop]:
            frame = bisect_right(times, t) - 1
            marks.append(dict(event=name, at=at, frame=frame, offset=round(t-times[first], 6),
                              frame_offset=frame-first))
    return marks


def ranges(times, limit, issues, min_seconds=0, min_frames=1, observed=None):
    """Exclude any frame touched by [start, end), preserving the evidence behind each union."""
    stop = bisect_right(times, _snap(times, limit)) - 1
    spans = []
    for index, issue in enumerate(issues):
        a, b = issue["src"]
        start, end = _snap(times, a), _snap(times, b)
        if end <= start:  # A sub-microsecond issue still touches at least one frame.
            start, end = a, b
        left = bisect_right(times, start) - 1
        right = min(stop, bisect_left(times, end))
        if left < right:
            spans.append((left, right, index))
    merged = []
    for left, right, index in sorted(spans):
        if merged and left <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], right)
            merged[-1][2].append(index)
        else:
            merged.append([left, right, [index]])
    excluded = [dict(_span(times, a, b), issue_indices=sorted(indices)) for a, b, indices in merged]
    candidates = []
    cursor = 0
    for left, right, _ in merged + [[stop, stop, []]]:
        if left - cursor >= min_frames and times[left] - times[cursor] + 1e-12 >= min_seconds:
            span = _span(times, cursor, left)
            span["markers"] = _markers(times, cursor, left, observed)
            candidates.append(span)
        cursor = right
    return dict(candidates=candidates, excluded=excluded, considered_frames=stop,
                considered_seconds=round(times[stop], 6))
