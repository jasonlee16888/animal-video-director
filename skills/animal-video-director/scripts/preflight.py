"""Offline rehearsal and a draft-bound decision before a new shoot."""
import hashlib
import json

import mouths
import speech
import project as p
import story


def scaffold():
    return dict(version=1, options=[dict(opening="", action="", risk="") for _ in range(2)],
                choice=1, why="", question="", proof="",
                hook=dict(shot="", beat=1), peak=dict(shot="", beat=1),
                reaction=dict(shot="", beat=2))


def active(root, f):
    return "preflight" in f or (root/"preflight-template.json").is_file()


def moments(timeline):
    """Keep the author's beat numbers when the edit trims a take."""
    for s in timeline:
        shift = s.get("planned_src", s["src"])[0] - s["src"][0]
        for i, (a, b, text) in enumerate(s.get("direction", {}).get("beats", []), 1):
            lo, hi = a + shift, b + shift
            if hi <= 0 or lo >= s["src"][1]-s["src"][0]:
                continue
            start = max(s["start"], s["start"] + lo)
            end = min(s["end"], s["start"] + hi)
            if end > start:
                yield dict(shot=s["id"], beat=i, start=round(start, 6), end=round(end, 6),
                           text=text, trimmed=lo < -1e-6 or b+shift > s["src"][1]-s["src"][0]+1e-6)


def pick(events, ref):
    if isinstance(ref, dict) and type(ref.get("beat")) is int:
        return next((e for e in events if all(e[k] == ref.get(k) for k in ("shot","beat"))), None)


def exchanges(f, timeline, events, issues):
    """Optional two-pet vignette list. Check cut timing, not acting quality."""
    spec = f.get("preflight")
    if not isinstance(spec, dict) or "duo" not in spec:
        return []
    duo = spec["duo"]
    pair = duo.get("cast") if isinstance(duo, dict) else None
    if not (isinstance(pair, list) and len(pair) == 2 and pair[0] != pair[1]
            and all(isinstance(actor, str) and actor in f["cast"] for actor in pair)):
        issues.append("duo.cast 需要两个不同的出镜角色 ID")
        return []
    quiet = duo.get("calls_only", [])
    if not isinstance(quiet, list) or not all(actor in pair for actor in quiet):
        issues.append("duo.calls_only 只能列出不用人声的搭档 ID")
    elif quiet:
        for i,c in enumerate(f["captions"], 1):
            if c.get("speaker") in quiet and c.get("spoken", True):
                issues.append(f"第 {i} 条是动物的字幕，设置 spoken=false，叫声单独配音效")
            elif c.get("spoken", True) and not story.filled(c.get("speaker")):
                issues.append(f"第 {i} 条请明确人声 speaker 或将纯字幕设为 spoken=false")
    scenes = duo.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        issues.append("duo.scenes 至少需要一次动作和回应")
        return []
    cast = {s["id"]: f["takes"][s["take"]]["cast"] for s in timeline}
    rows, last, seen = [], -1, set()
    for i, scene in enumerate(scenes, 1):
        label = f"搭档第 {i} 段"
        if not isinstance(scene, dict) or not all(story.filled(scene.get(k)) for k in ("situation","sound")):
            issues.append(label+" 写清眼前这件事 situation 和声音安排 sound")
            continue
        start, reply = (pick(events, scene.get(k)) for k in ("action","reply"))
        if not start or not reply or start["trimmed"] or reply["trimmed"]:
            issues.append(label+" 的 action 和 reply 必须指向剪辑中完整保留的动作")
            continue
        if start["start"] < last or reply["start"] < start["end"]:
            issues.append(label+" 请按剪辑顺序给另一个角色留出回应")
            continue
        actors = [scene[k].get("actor") for k in ("action","reply")]
        if actors not in (pair, pair[::-1]) or any(
                actor not in cast[e["shot"]] for actor,e in zip(actors,(start,reply))):
            issues.append(label+" 请让两位搭档分别做动作和回应，核对素材 cast")
            continue
        situation = scene["situation"].strip()
        if situation in seen:
            issues.append(label+" 事件重复，请写出这次的变化")
            continue
        seen.add(situation)
        last = reply["end"]
        rows.append(dict(situation=situation, actors=actors, action=start, reply=reply,
                         sound=scene["sound"], start=start["start"], end=last))
    return rows


def player(f, timeline):
    spec = f.get("preflight")
    peak = pick(moments(timeline), spec.get("peak")) if isinstance(spec, dict) else None
    cues = mouths.inspect(f, timeline)[1]
    if f.get("subtitles", True):
        matched = {(r["start"], r["text"]) for r in cues}
        cues.extend(dict(c, kind="caption") for c in f["captions"] if (c["start"], c["text"]) not in matched)
    scenes = exchanges(f, timeline, list(moments(timeline)), [])
    return dict(opening=3, peak=peak["start"] if peak else None, cues=cues,
                exchanges=[[s["start"],s["end"]] for s in scenes])


def draft(root, f, timeline):
    # An illustration can change under the same filename. Mix files and billing stay independent.
    refs = {s.get("direction", {}).get("image") for s in f["shots"]}
    refs.update(t.get(k) for t in f["takes"].values() for k in ("first_frame","last_frame"))
    refs.add("beats.json")
    images = {}
    for name in filter(None, refs):
        path = p.local(root, name)
        images[name] = p.digest(path) if path.is_file() else None
    # A longer off-camera line may touch an additional shot that was never checked.
    crossings = [[c["start"],[s["id"] for s in timeline
                               if s["start"] < c["end"] and s["end"] > c["start"]]]
                 for c in speech.spoken(f) if isinstance(c.get("mouth"),dict)
                 and c["mouth"].get("route") == "offscreen"]
    data = [story.key(f), f.get("pilot"), images, crossings]
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def inspect(f, events, total, issues):
    spec = f.get("preflight")
    if not isinstance(spec, dict) or type(spec.get("version")) is not int or spec["version"] != 1:
        issues.append("按 preflight-template.json 补回 film.json 的 preflight")
        return {}
    if f.get("speech","auto") == "auto" and speech.spoken(f):
        issues.append("明确选择 speech。单人讲话也要分清现场对白 dialogue、心声 inner 和旁白 narration，多种声音用 mixed")
    if "director" not in f or "story" not in f:
        issues.append("完整预演需要 director 和 story")
    options, choice = spec.get("options"), spec.get("choice")
    if not isinstance(options, list) or not options:
        issues.append("在 options 里写候选拍法")
    else:
        if len(options) == 1 and not story.filled(spec.get("fixed")):
            issues.append("比较两种不同动作。用户已指定演法时在 fixed 保留原要求")
        if not all(isinstance(o,dict) and all(story.filled(o.get(k)) for k in ("opening","action","risk"))
                   for o in options):
            issues.append("每种拍法都要有第一眼 opening、动物的动作 action 和可能看错的地方 risk")
        elif len({o["action"].strip() for o in options}) < len(options):
            issues.append("候选动作重复，换动物的做法，别只换形容词")
        if type(choice) is not int or not 1 <= choice <= len(options):
            issues.append("choice 从 1 开始，指向选中的拍法")
    for k, hint in (("why","为什么选这个动作"), ("question","看完开场想知道什么"),
                    ("proof","哪处可见变化能让观众认出结果")):
        if not story.filled(spec.get(k)):
            issues.append("补全 preflight."+k+"，写出"+hint)
    marks = {}
    for k in ("hook", "peak", "reaction"):
        event = pick(events, spec.get(k))
        if not event:
            issues.append(k+" 请指定剪辑保留的 shot 和 beat，节拍从 1 开始")
        elif event["trimmed"]:
            issues.append(k+" 指向截断的动作。拆出保留的节拍，复核剪入点与剪出点")
        else:
            marks[k] = event
    if "hook" in marks and marks["hook"]["end"] > min(3,total)+1e-6:
        issues.append("前三秒没有完整开场线索。把先能看见的细节单列为一拍，别预告后面的结果")
    if len(marks) == 3:
        a,b,c = [marks[k]["start"] for k in ("hook","peak","reaction")]
        if a > b or b > c or (b == c and total >= 1):
            issues.append("按开场、关键动作、可见后果排序。反应要在关键动作之后给到")
    return marks


def waits(root, f, timeline):
    import beats
    total = timeline[-1]["end"]
    path = p.local(root, "beats.json")
    notes = []
    if path.is_file():
        for r in beats.schedule(f, p.load(path), timeline)["reveals"]:
            delay = r["wait"]
            if delay is not None and delay >= 8 and delay >= total/3:
                notes.append(f'从 {r["at"]-delay:g} 秒到 {r["at"]:g} 秒等了 {delay:g} 秒。'
                             '中间哪一拍改变了观众的猜测？若没有，提前给线索或删去重复动作。')
    return notes


def reading(events, limit=None):
    return "".join(f'{e["start"]:05.2f}–{e["end"]:05.2f}  {e["text"]}\n'
                   for e in events if not e["trimmed"] and (limit is None or e["end"] <= limit+1e-6))


def assess(root, f, timeline, review=None, write=False, planned=False):
    full = active(root, f)
    issues, rows = mouths.inspect(f, timeline)
    events = list(moments(timeline))
    total = timeline[-1]["end"]
    notes = waits(root, f, timeline)
    marks = inspect(f, events, total, issues) if full else {}
    scenes = exchanges(f, timeline, events, issues)
    if any(e["trimmed"] for e in events):
        notes.append("纯文字预演隐藏了被剪断的动作。用实际画面检查剪点。")
    key = draft(root,f,timeline)
    board = root/"storyboard.html"
    stamp = root/"preflight-board.json"
    if planned and full and "director" in f:
        p.dump(stamp, dict(draft=key, board=p.digest(board)))
    if full and not (stamp.is_file() and board.is_file()
                     and p.load(stamp)==dict(draft=key, board=p.digest(board))):
        issues.append("当前版本尚未生成预演，请重新运行 plan")
    form = dict(draft=key, method="", first="", interest="", turn="", gap="", verdict="")
    path = root/"preflight-review.json"
    old = p.load(path) if path.is_file() else {}

    def valid(record):
        return (record.get("draft")==key and record.get("method") in ("independent","self","viewer")
                and record.get("verdict") in ("pass","revise")
                and all(story.filled(record.get(k)) for k in ("first","interest","turn"))
                and isinstance(record.get("gap"), str)
                and (story.filled(record["gap"]) if record["verdict"]=="revise" else not record["gap"].strip()))

    if review is not None:
        p.need(full, "legacy diagnostic only. Add preflight to enable rehearsal")
        p.need(not issues, "fix preflight: "+" / ".join(issues))
        old = p.load(review)
        p.need(old.get("draft")==key, "stale rehearsal, repeat plan and review")
        p.need(valid(old), "record method, first, interest, turn and verdict. Revise needs a gap, pass needs none")
        p.dump(path, {k:old[k] for k in form})
    state = "fix" if issues else "diagnostic" if not full else old["verdict"] if valid(old) else "stale" if old else "unread"
    result = dict(state=state, draft=key, required=full, issues=issues, notes=notes, marks=marks, lines=rows,
                  exchanges=scenes,
                  method=old["method"] if full and valid(old) else None,
                  gap=old["gap"] if full and valid(old) else None)
    if write:
        p.write(root/"opening.txt", reading(events, 3))
        p.write(root/"silent.txt", reading(events))
        if full:
            p.dump(root/"preflight-form.json", form)
        p.dump(root/"preflight-check.json", result)
    return result


def gate(root,f):
    if active(root,f) or mouths.enabled(f):
        report = assess(root,f,p.validate(f))
        if report["state"] not in ("pass","diagnostic"):
            return dict(action="preflight", allow_click=False, **report)
