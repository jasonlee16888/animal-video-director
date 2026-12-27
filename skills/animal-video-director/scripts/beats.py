"""Check the edited comedy timing and plan voice, score, room and spot cues offline."""
from pathlib import Path
import re
import unicodedata

import captions
from project import dump, load, local, need, number, validate
from series import _words
import speech


def add_commands(sub):
    q = sub("beats", "plan sound around reveals and check casting, pauses and early captions")
    q.add_argument("--sheet", type=Path, help="use this JSON instead of the project's beats.json")


def normalized(text):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", text).casefold())


def performances(f, sheet, timeline, issues):
    lines, mode = speech.plan(f, timeline)
    if mode["mode"] in ("silent", "wordless"):
        return lines, mode["mode"]
    by_voice = {}
    names = set()
    labels = sheet.get("voices", {})
    pairs = sheet.get("allow_shared", [])
    need(isinstance(labels, dict) and isinstance(pairs, list), "use a voices map and allow_shared pairs")
    for n, (line, cue) in enumerate(zip(lines, speech.spoken(f)), 1):
        role = _words(line["speaker"])
        names.add(role)
        if not cue.get("direction", "").strip():
            issues.append(f"第 {n} 句缺少表演提示。写出{role}对谁开口，哪一个字要忍住或放开。")
        else:
            _words(cue["direction"])
        voice = labels.get(role, line.get("voice_note"))
        if not voice:
            issues.append(f"第 {n} 句的{role}没有选声说明。先写 voice_cast 或指定公开的试音代号。")
            continue
        if role in labels:
            line["audition"] = _words(labels[role])
        key = normalized(_words(voice))
        need(key, "use a descriptive voice label")
        by_voice.setdefault(key, set()).add(role)
    need(not set(labels)-names, "voices contains a non-speaking role")
    shared = []
    for pair in pairs:
        need(isinstance(pair, list) and len(pair) == 2 and len(set(pair)) == 2 and
             set(pair) <= names, "allow_shared needs a pair of different speaking roles")
        shared.append(set(pair))
    for roles in by_voice.values():
        for a in sorted(roles):
            for b in sorted(roles):
                if a < b and {a, b} not in shared:
                    issues.append(f"{a} 和 {b} 的音色标记相同。分开试音，确认有意兼角再填 allow_shared。")
    return lines, mode["mode"]


def automatic(f, timeline):
    """Flag ambiguous multi-role auditions even in a dialogue scene with no reveal."""
    if len({c.get("speaker","lead") for c in speech.spoken(f)}) < 2:
        return []
    issues = []
    performances(f, {}, timeline, issues)
    return issues


def schedule(f, sheet, timeline):
    need(isinstance(sheet, dict) and not set(sheet)-{
        "reveals", "room", "score", "foley", "voices", "allow_shared"
    }, "unknown beat sheet field, use --sheet for a standalone example")
    total = timeline[-1]["end"]
    shots = {row["id"]: row for row in timeline}
    # Stabilize adjacent intervals, including 4.2 + .4 versus 4.6.
    epsilon = 1e-9

    def at(value):
        if isinstance(value, dict):
            need(set(value) <= {"shot", "offset"} and value.get("shot") in shots,
                 "use an edited shot and optional offset")
            shot = shots[value["shot"]]
            value = round(shot["start"] + number(value.get("offset", 0)), 9)
            need(value < shot["end"]-epsilon, "offset outside edited shot")
        need(number(value) < total-epsilon, "beat outside edit")
        return value

    issues, marks, cues = [], [], []
    lines, mode = performances(f, sheet, timeline, issues)
    visible = [(c["start"], c["text"], f"字幕 {n}") for n, c in enumerate(f["captions"], 1)]
    if f.get("subtitles") is False:
        visible = [(c["start"], c["text"], "对白") for c in lines]
    for card in f.get("notices", []):
        visible.append((card["start"], card["sender"] + " " + card.get("text", ""), "消息"))
        if "reply" in card:
            visible.append((card["reply_at"], card["reply"], "回复"))

    def add(role, start, sound, end=None):
        _words(sound)
        if mode != "silent":
            row = dict(role=role, at=start, sound=sound)
            if end is not None:
                row["end"] = end
            cues.append(row)

    if "room" in sheet:
        add("room", 0, sheet["room"], total)
    score = sheet.get("score")
    if "score" in sheet:
        _words(score)
    music_start = 0
    need(isinstance(sheet.get("foley", []), list), "foley needs a list of spot sounds")
    for item in sheet.get("foley", []):
        need(isinstance(item, dict) and set(item) == {"at", "sound"}, "foley needs at and sound")
        add("foley", at(item["at"]), item["sound"])
    reveals = sheet.get("reveals", [])
    need(isinstance(reveals, list) and (reveals or lines or cues or score),
         "supply reveals, dialogue or a sound plan")
    for n, row in enumerate(reveals, 1):
        need(isinstance(row, dict) and not set(row)-{
            "setup", "at", "event", "protect", "hold", "effect", "cut_score", "resume"
        }, "unknown reveal field")
        t = at(row["at"])
        earlier = at(row["setup"]) if "setup" in row else None
        end = round(t + number(row.get("hold", 0), "hold"), 9)
        need((earlier is None or earlier < t) and end <= total+epsilon and
             (not marks or (t > marks[-1]["at"] and t >= marks[-1]["hold_until"]-epsilon)),
             "check reveal order, setup and reaction interval")
        marks.append(dict(event=_words(row["event"]), at=t, hold_until=end,
                          wait=round(t-earlier, 6) if earlier is not None else None))
        words = row.get("protect", [])
        need(isinstance(words, list), "protect needs a list of reveal words")
        for word in words:
            key = normalized(_words(word))
            need(key, "empty reveal word")
            for start, text, source in visible:
                if start < t-epsilon and key in normalized(text):
                    issues.append(f"{source} 在 {start:g} 秒提前露出“{word}”。拆开这句，答案留到 {t:g} 秒。")
        if end > t:
            for line in lines:
                if line["start"] < end-epsilon and line["end"] > t+epsilon:
                    issues.append(f"{line['speaker']} 的台词压住第 {n} 处反应。给 {t:g} 至 {end:g} 秒留白。")
        if "effect" in row:
            add("foley", t, row["effect"])
        cut = row.get("cut_score", False)
        need(type(cut) is bool and ("resume" not in row or cut), "resume needs cut_score=true")
        if cut:
            need(score and music_start <= t, "cannot cut an absent or already stopped score")
            if t > music_start:
                add("score", music_start, score, t)
            music_start = at(row["resume"]) if "resume" in row else total
            need(music_start > t and music_start >= end-epsilon, "resume after the reaction")
            add("score_gap", t, "停配乐，保留现场声", music_start)
    if score and music_start < total:
        add("score", music_start, score, total)
    for cue in list(cues):
        if cue["role"] == "score":
            for line in lines:
                a, b = max(cue["at"], line["start"]), min(cue["end"], line["end"])
                if b > a:
                    add("duck", a, "压低配乐，听清这句", b)
    cues.sort(key=lambda item: item["at"])
    return dict(seconds=total, mode=mode, state="revise" if issues else "planned",
                issues=issues, reveals=marks, cues=cues, performances=lines)


def build(root, f, sheet, timeline, *, example=False, draft=False):
    output = "beat-example.json" if example else "beat-draft.json" if draft else "beat-plan.json"
    report = dict(schedule(f, sheet, timeline), file=output, example=example)
    path = local(root,output)
    need(path == root/output, "unexpected beat output location")
    dump(path, report)
    return {k: report[k] for k in ("file", "seconds", "mode", "state", "issues", "example")}


def process(root, f, a):
    sheet = load(a.sheet or local(root, "beats.json"))
    if a.sheet and "example" in sheet:
        need(a.sheet.resolve() != (root/"beat-example.json").resolve(), "use a separate example input")
        sample = sheet.pop("example")
        duration = number(sample["seconds"])
        need(duration > 0, "sample needs a positive duration")
        if sample["captions"]:
            captions.clean(sample["captions"], duration)
        sample.update(sound="mix", tracks=[])
        return build(root, sample, sheet, [dict(id="film", end=duration, start=0)], example=True)
    draft = a.sheet is not None and a.sheet.resolve() != (root/"beats.json").resolve()
    if draft:
        need(a.sheet.resolve() != (root/"beat-draft.json").resolve(), "use a separate draft input")
    return build(root, f, sheet, validate(f), draft=draft)
