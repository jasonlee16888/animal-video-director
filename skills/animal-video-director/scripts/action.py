"""Draft independent shots at existing beat boundaries. No bookings or edit mutations."""
import re

from project import dump, need

PRESS = re.compile(r"下沉|压得弯|下陷|被压|下坠的力|压倒|卸力|承受|接住|\b(?:sink\w*|sank|buckl\w*|compress\w*|sag\w*|catches|caught)\b", re.I)
LIFT = re.compile(r"上托|托高|抬起|托起|抬高|举起|上抬|向上推|撑起|顶起|重新站起|\b(?:lift\w*|heave\w*|raises?|push\w* up)\b", re.I)
NEGATIVE = re.compile(r"(?:不|没|避免|禁止|并未|不能|\bno\b|\bnot\b|without)[^。，；,.!?]{0,9}$", re.I)


def positive(pattern, text):
    return any(not NEGATIVE.search(text[:hit.start()]) for hit in pattern.finditer(text))


def phases(s):
    beats = s["direction"]["beats"]
    marks = s["direction"].get("split_after")
    if "split_after" in s["direction"]:
        need(isinstance(marks, list) and all(type(i) is int and 0 < i < len(beats) for i in marks)
             and sorted(set(marks)) == marks, s["id"]+": split_after needs ascending 1-based beat numbers before the last beat")
    for i, (a, b, text) in enumerate(beats):
        yield dict(shot=s["id"], start=s["src"][0]+a, end=s["src"][0]+b, text=text,
                   explicit=(i+1 in marks) if marks is not None else None)


def blocks(rows):
    loaded = False
    prior = None
    current = []
    for beat in rows:
        # Never join across an unplanned stretch of footage.
        if prior and abs(prior["end"]-beat["start"]) > 1e-6:
            if current:
                yield current
            current, loaded = [], False
        auto = (loaded and positive(LIFT,beat["text"]) and beat["explicit"] is None
                and prior and prior["explicit"] is None)
        if current and (prior["explicit"] or auto):
            current[-1]["split"] = "指定节拍" if prior["explicit"] else "承重后反向发力"
            loaded = False
        current.append(beat)
        loaded = loaded or positive(PRESS,beat["text"])
        prior = beat
    if current:
        yield current


def proposal(f, key, group, shots):
    import director
    parts = []
    first = 0
    for i, beat in enumerate(group):
        if "split" not in beat and i < len(group)-1:
            continue
        rows = group[first:i+1]
        a, b = rows[0]["start"], rows[-1]["end"]
        ids = list(dict.fromkeys(x["shot"] for x in rows))
        before = group[first-1]["text"] if first else shots[ids[0]]["before"]
        after = beat["text"] if i < len(group)-1 else shots[ids[-1]]["after"]
        lines = [director.header(f,key,b-a,abs(a)<1e-6), "开场 · "+before]
        for sid in ids:
            shot = shots[sid]
            fields = director.segment(shot)
            fields["动作节拍"] = " ".join(director.span(x["start"]-a,x["end"]-a)+" "+x["text"]
                                         for x in rows if x["shot"]==sid)
            # Do not echo all the original action or both phases in the state line.
            fields["衔接"] = shot["direction"]["continuity"]
            lines.append(director.labeled(fields))
        lines.append("收在 · "+after)
        parts.append(dict(shots=ids, src=[round(a,6),round(b,6)], before=before, after=after,
                          reason=beat.get("split","收束"), prompt="\n".join(lines)))
        first = i+1
    return dict(take=key, parts=parts, check="对齐交接处的支点、受力方向、景别和背景。逐段改写跨动作的物理与表情说明。")


def build(root, f, timeline, body):
    import director
    by_id = {s["id"]:s for s in f["shots"]}
    suggestions = []
    import mouths
    for key in f["takes"]:
        # Auto split drafts do not carry the source's speech windows.
        if mouths.directions(f,key) or mouths.framing(f,key):
            continue
        rows = [x for s in director.source(f,key) for x in phases(s)]
        for group in blocks(rows):
            if any("split" in beat for beat in group):
                suggestions.append(proposal(f,key,group,by_id))
    dump(root/"action-plan.json",dict(draft=True, suggestions=suggestions))
    if suggestions:
        body.extend(["","## 可以从这里拆镜", "", "试剪前先看两边能否接上。下列草案不改变拍摄清单和点数。"])
    for row in suggestions:
        body.extend(["", "### "+row["take"], row["check"]])
        for i, part in enumerate(row["parts"],1):
            body.extend(["",f'#### {i} · 素材 {director.span(*part["src"])} · {part["reason"]}',"",part["prompt"]])
    return suggestions
