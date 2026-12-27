"""Route spoken cues to framing, on-set dialogue or a separately verified sync pass."""
import math
import re

import series
import speech
from project import need, now

VISIBLE = ("native", "sync")
CLOSED = re.compile(
    r"闭[着紧]?嘴|闭口不[言语]|(?:嘴[巴唇部]?|双唇|口型|唇部)(?:始终|全程|保持|一直|自然|紧紧|完全|都|紧)*(?:闭[合着紧]?|合[上着拢]|不动)"
    r"|不(?:得|要)?(?:张嘴|开口|说话)|禁止(?:张嘴|开口|说话)|不做口型|(?:双唇|嘴唇)紧抿"
    r"|\b(?:closed[- ]mouth|(?:mouth|lips?) (?:[a-z]+ ){0,3}(?:shut|closed|still)|no (?:lip|mouth) movement|no talking)\b", re.I)
SILENT = re.compile(
    r"(?:只|仅)(?:录制?|保留|要|收录|有|采集)?(?:现场)?(?:环境声|环境音|自然声)|静音|无声画面|无音轨|禁止发声"
    r"|(?:无|不加|不要|不含|不录|禁止|没有)(?:任何)?(?:人声|台词|对白|对话)"
    r"|\b(?:no (?:embedded )?(?:dialogue|dialog|audio|speech|voices?|sound)|ambient (?:sound|audio) only|silent (?:clip|video|footage))\b", re.I)
OFF_CAMERA = re.compile(r"画外|画框外|镜头外|不入[镜画]|不露[嘴脸]|背影|背对|嘴部不可见|不拍[嘴脸]|"
                        r"\b(?:off[ -]?(?:camera|screen)|out of (?:shot|frame)|back (?:view|to camera))\b", re.I)
VISIBLE_FACE = re.compile(r"正脸|露脸|嘴部可见|嘴唇可见|看到嘴|看清嘴|拍到嘴|\b(?:face on camera|lips? visible)\b", re.I)
PLACEHOLDER = re.compile(r"待填|待定|待补|占位|^(?:无|未知|自动|无工具|none|unknown|tbd|todo|n/?a)$", re.I)


def enabled(f):
    return bool(f.get("preflight")) or any("mouth" in c for c in f["captions"])


def check_beds(f):
    """A complete production soundtrack carries the native voice even in the beds-only cut."""
    if enabled(f) and any(t.get("avd_conform") == "native" for t in f["tracks"]):
        need(not any(isinstance(c.get("mouth"), dict) and c["mouth"].get("route") == "native"
                     for c in f["captions"]),
             "native dialogue conflicts with --native-db. Use a separate voice stem and clean room tone")


def review_lines(f, timeline, start, end):
    """Freeze the spoken line numbers and local clock of this voiced export, even after recuts."""
    if not enabled(f):
        return []
    issues, rows = inspect(f, timeline)
    need(not issues, "fix dialogue plan before export: " + " / ".join(issues))
    return [dict(line=r["line"], speaker=r["speaker"], text=r["text"], route=r["route"],
                 start=round(max(start, r["start"])-start, 6), end=round(min(end, r["end"])-start, 6),
                 clipped=r["start"] < start or r["end"] > end, verdict="unchecked")
            for r in rows if r["kind"] == "dialogue" and r["start"] < end and r["end"] > start]


def _expected(row):
    return "matched" if row["route"] in VISIBLE else "offscreen"


def review_line(report, line, observed, verdict, note):
    """Return false on a contradictory pass. The caller persists the revocation before failing."""
    row = next((r for r in report.get("mouths", []) if r["line"] == line), None)
    need(row, "no such dialogue line in this export")
    need(observed in ("matched", "offscreen", "closed", "drift") and verdict in ("pass", "revise")
         and _public(note), "line review needs --observed, --verdict and --note with evidence")
    result = verdict if observed == _expected(row) else "revise"
    row.update(observed=observed, verdict=result, note=note)
    report.setdefault("notes", []).append([now(), f"line {line} {observed}", result, note])
    if result == "revise":
        report["picture"] = "revise"
    return result == verdict


def require_review(report):
    pending = [str(r["line"]) for r in report.get("mouths", [])
               if r["verdict"] != "pass" or r.get("observed") != _expected(r)]
    need(not pending, "review dialogue with --line before passing picture: " + ", ".join(pending))


def _public(value, minimum=1):
    try:
        text = series._words(value).strip()
    except ValueError:
        return ""
    return text if len(re.sub(r"[\W_]", "", text)) >= minimum and not PLACEHOLDER.search(text) else ""


def _conflict(f, take, shot, row):
    """Flag common explicit contradictions. A human still checks who is speaking."""
    direct = shot.get("direction", {})
    fields = [take["prompt"], take.get("native_ambience", ""), *take.get("realism", {}).values(),
              *[f.get("director", {}).get(k, "") for k in ("sound", "camera", "continuity")],
              shot["action"], row["evidence"], *[direct.get(k, "") for k in
              ("composition", "expression", "camera", "continuity", "avoid", "sound")]]
    offset = shot.get("planned_src", shot["src"])[0]
    lo, hi = row["source"]
    fields += [text for a, b, text in direct.get("beats", []) if offset+a < hi and offset+b > lo]
    for value in fields:
        if not isinstance(value, str):
            continue
        for pattern in ((CLOSED, SILENT) if row["route"] == "native" else (CLOSED,)):
            for match in pattern.finditer(value):
                # A closed mouth AFTER a line is different from a direction to keep it closed.
                if not re.search(r"(?:禁止|避免|不要|不得|说完后?|尾音后|收声后|收尾时|最后|后再|never |avoid )$",
                                 value[:match.start()], re.I):
                    return match.group()


def inspect(f, timeline):
    """Audit any script, including a legacy film. Only the caller decides whether to gate."""
    issues, rows = [], []
    mode = speech.treatment(f)[0]
    for line, cue in enumerate(speech.spoken(f), 1):
        a, b = cue["start"], cue["end"]
        shots = [s for s in timeline if s["start"] < b and s["end"] > a]
        kind = cue["kind"] if mode == "mixed" else mode
        label = f"第 {line} 句（{a:g}–{b:g} 秒）"
        row = dict(line=line, speaker=cue.get("speaker", "lead"), text=cue["text"],
                   start=a, end=b, shots=[s["id"] for s in shots], kind=kind, route=kind, evidence="")
        rows.append(row)
        if kind != "dialogue":
            if "mouth" in cue or cue.get("kind") == "dialogue":
                issues.append(label+" 是心声或旁白。若角色要开口，请明确用 dialogue 或 mixed")
            continue

        m = cue.get("mouth")
        if not isinstance(m, dict):
            m = {}
        route = m.get("route")
        actor = _public(cue.get("speaker"))
        evidence = _public(m.get("evidence"), 4)
        row.update(route="missing", evidence=evidence)
        if route not in (*VISIBLE, "offscreen"):
            issues.append(label+" 缺对白口型方案，填 mouth.route 和 evidence")
            continue
        row["route"] = route
        if not actor:
            issues.append(label+" 用 speaker 标明说话者")
        if not evidence:
            issues.append(label+" 在 mouth.evidence 写清嘴部如何表演或全程如何留在画外")
        if route == "offscreen":
            if VISIBLE_FACE.search(evidence) and not OFF_CAMERA.search(evidence):
                issues.append(label+" 画外机位与露嘴说明冲突，检查整个发声时段")
            continue
        if route == "sync":
            row["tool"] = _public(m.get("tool"))
            if not row["tool"]:
                issues.append(label+" 后期对口型须填写实际可用的 mouth.tool")
        if "director" not in f:
            issues.append(label+" 可见对白需要完整的逐镜导演稿")
        w = m.get("window")
        if not (isinstance(w, list) and len(w) == 2 and
                all(type(x) in (int, float) and math.isfinite(x) for x in w) and 0 <= w[0] < w[1]):
            issues.append(label+" 请在 mouth.window 填成片秒数 [开口,收声]")
            continue
        row["window"] = w
        if abs(w[0]-a) > .5/f["fps"] or b > w[1]+.5/f["fps"]:
            issues.append(label+" 配音起点或尾字超出口型计划，请重听后核对窗口")
        if len(shots) != 1 or w[0] < shots[0]["start"]-1e-6 or w[1] > shots[0]["end"]+1e-6:
            issues.append(label+" 可见对白跨过切点。请在换气处拆句，或整句改成画外")
            continue
        shot = shots[0]
        key = shot["take"]
        take = f["takes"][key]
        if not actor or actor not in take["cast"]:
            issues.append(label+" 可见的说话者必须对应 "+key+" 的出镜角色 ID")
            continue
        src = shot["src"]
        mapped = [round(src[0] + t - shot["start"], 6) for t in w]
        if mapped[1] > src[1]+1e-6 or mapped[1] > take["seconds"]+1e-6:
            issues.append(label+" 口型超出素材可用区间，请复核取帧与时长")
            continue
        row.update(take=key, source=mapped)
        conflict = _conflict(f, take, shot, row)
        if conflict:
            issues.append(label+f" 与 {key} 中的“{conflict}”冲突。请标清角色、时段并消除矛盾指令")

    # A reused source must not visibly utter a different line or move its lips under silence.
    used = [r for r in rows if "source" in r]
    for i, row in enumerate(used):
        lo, hi = row["source"]
        for other in used[:i]:
            if (row["shots"] == other["shots"] and lo < other["source"][1] and hi > other["source"][0]):
                issues.append(f'第 {row["line"]} 句与第 {other["line"]} 句的口型时段重叠')
        for s in timeline:
            if s["id"] in row["shots"] or s["take"] != row["take"] or s["src"][0] >= hi or s["src"][1] <= lo:
                continue
            if not any(r["shots"] == [s["id"]] and all(r.get(k) == row.get(k) for k in
                       ("speaker", "text", "route", "source", "evidence", "tool")) for r in used):
                issues.append(f'{s["id"]} 复用了第 {row["line"]} 句开口的素材，核对台词或另选无冲突片段')
    return issues, rows


def directions(f, key, shot_id=None, audit=None):
    """Return de-duplicated events on the take clock or a shot's untrimmed prompt clock."""
    if not enabled(f) or not any(isinstance(c.get("mouth"), dict) and c["mouth"].get("route") in VISIBLE
                                 for c in f["captions"]):
        return []
    if audit is None:
        from project import validate
        timeline = validate(f, outline=True)
        rows = inspect(f, timeline)[1]
    else:
        timeline, rows = audit
    offsets = {s["id"]: s.get("planned_src", s["src"])[0] for s in timeline}
    events = []
    for row in rows:
        if row.get("take") != key or (shot_id is not None and shot_id not in row["shots"]):
            continue
        a, b = (t - offsets.get(shot_id, 0) for t in row["source"])
        event = (a, b, row["route"], row["speaker"], row["text"], row["evidence"])
        if event not in events:
            events.append(event)
    return sorted(events)


def for_take(f, key, audit=None):
    """Return checks on the source clock for every affected cut, including off-camera speech."""
    if audit is None:
        from project import validate
        timeline = validate(f, outline=True)
        rows = inspect(f, timeline)[1]
    else:
        timeline, rows = audit
    for s in timeline:
        if s["take"] != key:
            continue
        for row in rows:
            if row["kind"] != "dialogue" or s["id"] not in row["shots"]:
                continue
            a = s["src"][0] + max(row["start"], s["start"]) - s["start"]
            b = s["src"][0] + min(row["end"], s["end"]) - s["start"]
            cue = f'第 {row["line"]} 句 · {row["speaker"]} · 素材 {a:g}–{b:g} 秒'
            test = {"native":"原速听原话，核对起音、口型和收声",
                    "sync":"检查脸部表演和录音对齐，确认已另做口型",
                    "offscreen":"整句不露说话者的嘴，检查转身和反光"}
            yield dict(shot=s["id"], speaker=row["speaker"], route=row["route"], evidence=row["evidence"],
                       check=cue+" · "+test.get(row["route"], "缺少口型计划")+"。"+row["evidence"])


def framing(f, key, shot_id=None, audit=None):
    """Keep the framing instruction stable as audio is fitted within an edit."""
    if not enabled(f) or not any(isinstance(c.get("mouth"), dict) and c["mouth"].get("route") == "offscreen"
                                 for c in f["captions"]):
        return []
    return list(dict.fromkeys(
        f'画外对白机位 · {line["shot"]} · {line["speaker"]} 发声时嘴部始终在画外。{line["evidence"]}'
        for line in for_take(f, key, audit)
        if line["route"]=="offscreen" and (shot_id is None or shot_id==line["shot"])))
