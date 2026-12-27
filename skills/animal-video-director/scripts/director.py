"""Compile independent shot instructions and continuous source prompts. No network or model SDK."""
import base64
import re

import looks
import frame_pair
import photography
import realism
import series
import storyboard
from project import dump, local, need, number, validate, write

GLOBAL = {"camera": "摄影基调", "color": "全片色彩", "continuity": "连续性", "sound": "声音设计"}
DETAIL = {"purpose": "戏剧目的", "setting": "现场", "lens": "景别与机位", "composition": "构图",
          "light": "光源", "color": "色彩与质感", "expression": "细微反应", "camera": "运镜",
          "physics": "受力与环境反馈", "continuity": "衔接", "avoid": "禁止项", "sound": "声音"}
LOCAL_STYLE = {"A1": "电影三维，表演有重心，材质受现场光影响。",
               "B2": "彩色手绘，线条与局部色块随动作逐格变化。",
               "B4": "像素剧场，轮廓清楚，整像素位移，动作逐帧造型。"}
TARGETS = ("generic", "flow", "json", "i2v")
FILLER = re.compile(r"(?:^同上|同上[。 ，,]|同上$)|如前所述|承接上文|参考上镜|待填|待定|待补|占位符|上个镜头一样|"
                    r"\b(?:tbd|todo|placeholder|lorem ipsum|same as (?:above|before|previous))\b", re.I)
EMPTY_STYLE = re.compile(r"电影感|超高清|高级感|画质|质感拉满|大片感|史诗感|真实感|精美|震撼|"
                         r"\b(?:[48]k|cinematic|masterpiece|epic|ultra|hd|beautiful)\b", re.I)


def scaffold():
    return dict(version=1, **dict.fromkeys(GLOBAL, ""))


def template():
    return dict(director=scaffold(), direction={**dict.fromkeys(DETAIL, ""), "beats": [[0, None, ""], [None, None, ""]]})


def detail(text, path, minimum=10):
    need(isinstance(text, str) and not FILLER.search(text), path+" · replace placeholder with a concrete detail")
    compact = re.sub(r"[\W_]", "", EMPTY_STYLE.sub("", text).casefold())
    need(len(compact) >= minimum and len(set(compact)) >= min(5, minimum),
         path+" · specify visible or audible detail, not labels")
    return compact


def check(f):
    d = f["director"]
    need(isinstance(d, dict) and type(d.get("version")) is int and d["version"] == 1, "expected director version 1")
    detail(f["world"], "world")
    for actor, look in f["cast"].items():
        detail(look, "cast."+actor, 6)
    seen = set()
    for name in GLOBAL:
        token = detail(d.get(name), "director."+name)
        need(token not in seen, "duplicate director."+name)
        seen.add(token)
    seen_actions = {}
    for s in f["shots"]:
        path = s["id"]+".direction"
        row = s.get("direction")
        need(isinstance(row, dict), path+" · fill direction-template.json fields in film.json")
        seen = set()
        for name in DETAIL:
            token = detail(row.get(name), path+"."+name)
            need(token not in seen, path+"."+name+" · repeated field")
            seen.add(token)
        for name in ("before", "action", "after", "check"):
            detail(s[name], s["id"]+"."+name, 4)
        beats = row.get("beats")
        a, b = s["src"]
        need(isinstance(beats, list) and len(beats) >= (2 if b-a >= 1 else 1),
             path+".beats · show the change and its consequence")
        last, texts = 0, []
        for i, beat in enumerate(beats):
            label = f"{path}.beats[{i}]"
            need(isinstance(beat, list) and len(beat) == 3, label+" · [start,end,visible change]")
            start, end = number(beat[0], label), number(beat[1], label)
            need(abs(start-last) < 1e-6 and end > start, label+" · gap, overlap or reversed interval")
            token = detail(beat[2], label, 8)
            need(token not in texts, label+" · repeated action")
            texts.append(token)
            last = end
        need(abs(last-(b-a)) < 1e-6, path+f".beats · cover 0 to {b-a:g}s of the shot")
        identity = (s["take"], a, b)
        need(seen_actions.setdefault(tuple(texts), identity) == identity, path+".beats · duplicate shot choreography")
    for key, take in f["takes"].items():
        frame_pair.ambience(take)
        if "last_frame" in take:
            need(take.get("first_frame") and take["last_frame"], key+" · last_frame requires first_frame")
        parts = source(f, key)
        need(parts, key+" · missing shot direction")
        if parts[0]["src"][0] > 0 or "opening" in take:
            detail(take.get("opening"), key+".opening (start of source)")
        need(not FILLER.search(take["prompt"]), key+".prompt · replace placeholder with a continuous action")


def source(f, key):
    """Editorial reuse never creates an extra generation. Reject incompatible overlaps."""
    parts = []
    for s in sorted((s for s in f["shots"] if s["take"] == key), key=lambda x: x["src"][0]):
        if parts and s["src"][0] < parts[-1]["src"][1]:
            prev = parts[-1]
            need(s["src"] == prev["src"] and segment(s) == segment(prev),
                 f'{key} · conflicting source windows {prev["id"]} / {s["id"]}')
            continue
        parts.append(s)
    return parts


def span(a, b):
    def seconds(t):
        return f"{t:.6f}".rstrip("0").rstrip(".")
    return f"{seconds(a)}–{seconds(b)}s"


def segment(s, offset=0):
    d = s["direction"]
    moves = " ".join(span(a+offset, b+offset)+" "+text for a,b,text in d["beats"])
    states = " ".join(label+" "+s[k].strip().rstrip("。.")+"。" for k,label in
                      (("before","起始"),("action","动作"),("after","落点")))
    return {"现场": d["setting"], "景别与机位": d["lens"], "构图": d["composition"],
            "光源": d["light"], "色彩与质感": d["color"],
            "动作节拍": moves, "细微反应": d["expression"], "运镜": d["camera"],
            "受力与环境反馈": d["physics"],
            "衔接": states+" "+d["continuity"],
            "禁止项": d["avoid"]}


def art(f):
    style = f["style"]
    if photography.profile(f):
        return looks.LOOKS[style]["look"]+" "+photography.profile(f)["look"]
    return LOCAL_STYLE[style] if style in LOCAL_STYLE else looks.LOOKS[style]["look"]


def labeled(fields):
    return "\n".join(f"{label} · {text}" for label, text in fields.items())


def header(f, key, seconds, source_start=True, dialogue=()):
    d = f["director"]
    rows = [f'{key} · {f["style"]} · {f["ratio"]} · {seconds:g}s · 1 take',
            art(f), f["world"], series.lines(f, key), d["camera"], d["color"], d["continuity"]]
    if realism.active(f):
        # Shot-specific writing replaces generic defaults. The take's opening
        # and action cues belong only to prompts that start at source time zero.
        stage, cfg = realism.options(f, key)
        rules = {}
        if source_start:
            if stage != "observe":
                rules["接触状态"] = realism.STATES[stage][1]
            for field, label in (("opening", "首帧"), *photography.LABELS.items()):
                if field in cfg:
                    rules[label] = cfg[field]
        for field, (label, default) in realism.AXES.items():
            if field == "animal" or source_start:
                value = cfg.get(field, default if field == "animal" else None)
                if value:
                    rules[label] = value
        if rules:
            rows.append(labeled(rules))
    if "formation" in f["takes"][key]:
        import formation
        rows.append("整条素材的群体走位，单独取景时按本段动作执行。\n" +
                    formation.prompt(f["takes"][key]["formation"]))
    sound = frame_pair.ambience(f["takes"][key])
    if any(route == "native" for _, _, route, *_ in dialogue):
        audio = "按下列同期对白录音，保留发音与唇形同步，不加旁白或配乐。"
        if sound:
            audio += "现场环境声为"+sound.rstrip("。")+"。"
    else:
        audio = ("只录现场环境声，" + sound.rstrip("。") + "。不加对白、旁白或配乐。"
                 if sound else "请输出无声画面。")
    rows.append("一个连续镜头，按秒推进，不切镜。画内无字、无标志。" + audio)
    for start, end, route, actor, text, evidence in dialogue:
        delivery = "同期对白，逐字说出" if route == "native" else "只演口型，按台词发音动作表演，后期另配声音"
        rows.append(f"{span(start, end)} · {actor} · {delivery}“{text}”。"
                    f"嘴部全程可见，唇形、下颌随音节变化，尾音收住。{evidence}")
    return "\n".join(rows)


def take_prompt(f, key):
    take = f["takes"][key]
    import mouths
    rows = [header(f, key, take["seconds"], dialogue=mouths.directions(f, key))]
    if take.get("opening"):
        rows.append("素材起始 · "+take["opening"])
    rows.extend(mouths.framing(f,key))
    rows.append(take["prompt"])
    for s in source(f, key):
        rows.extend(["素材 "+span(*s["src"]), labeled(segment(s, s["src"][0]))])
    return "\n".join(rows)+"\n"


def still(f, s):
    key = s["take"]
    base = [f'单幅首帧 · {f["style"]} · {f["ratio"]} · 无字无标志', art(f), f["world"],
            series.lines(f, key), f["director"]["color"]]
    if s["src"][0] == 0 and realism.active(f):
        stage, cfg = realism.options(f, key)
        base.extend([photography.STILL_STATES[stage], cfg.get("opening","")])
        base.extend(cfg.get(k,"") for k in ("setting","framing","light"))
    if "formation" in f["takes"][key]:
        group = f["takes"][key]["formation"]
        base.append(f'群体位置参照 · {group["landmark"]}，画面里区分{group["lead"]}和{group["group"]}。')
        if s["src"][0] == 0:
            base.append(f'开场可见{group["lead"]} {group["phases"][0][0]} 只。')
    base.append(s["before"])
    base.extend(s["direction"][k] for k in ("setting","lens","composition","light","color"))
    return "\n".join(filter(None, base))+"\n"


def shot(f, s):
    a,b = s.get("planned_src",s["src"])
    original = dict(s,src=[a,b])
    key, d = s["take"], s["direction"]
    fields = {"角色与固定特征": series.lines(f, key), **segment(s)}
    fields["现场"] = f["world"]+" "+fields["现场"]
    import mouths
    timeline = validate(f, outline=True) if mouths.enabled(f) else []
    audited = mouths.inspect(f, timeline)[1] if timeline else []
    events = mouths.directions(f, key, s["id"], (timeline, audited))
    framing = mouths.framing(f, key, s["id"], (timeline, audited))
    motion = "\n".join([header(f, key, b-a, a == 0, events), *framing, labeled(segment(s))])+"\n"
    lines = [" ".join(x for x in (span(c["start"],c["end"]), c.get("speaker"), c["text"],
                                 c.get("direction")) if x) for c in f["captions"]
             if c["start"] < s["end"] and c["end"] > s["start"]]
    for row in audited:
        if row["kind"] == "dialogue" and s["id"] in row["shots"]:
            note = {"native":"原声提取后逐字验收", "offscreen":"全句检查说话者嘴部是否在画外",
                    "sync":"需另用 "+row.get("tool", "")+" 对口型并验收"}.get(row["route"], "待定口型方案")
            lines.append(f'第 {row["line"]} 句 · {note} · {row["evidence"]}')
    info = {k:s[k] for k in ("id","start","end","src","take","before","action","after","check")}
    take = f["takes"][key]
    if "planned_src" in s:
        info["planned_src"] = s["planned_src"]
    if "last_frame" in take:
        info.update(first_frame=take["first_frame"], last_frame=take["last_frame"])
    if "native_ambience" in take:
        info["native_ambience"] = frame_pair.ambience(take)
    return dict(**info, purpose=d["purpose"], sound=d["sound"], fields=fields, lines=lines, beats=d["beats"],
                opening=still(f,original), motion=motion, negative_prompt=d["avoid"])


def book(f, tl):
    globals_ = {"场景": f["world"], "角色": "\n".join(k+" / "+v for k,v in f["cast"].items()),
                "画风": art(f), **{v:f["director"][k] for k,v in GLOBAL.items()}}
    for key, label in (("goal","目标"), ("hook","开场"), ("payoff","结尾")):
        if f.get("story",{}).get(key):
            globals_[label] = f["story"][key]
    return dict(version=1, title=f["title"], style=f["style"], ratio=f["ratio"], fps=f["fps"],
                seconds=tl[-1]["end"], source_seconds=sum(t["seconds"] for t in f["takes"].values()),
                globals=globals_, shots=[shot(f,s) for s in tl], note=f["director"].get("note",""),
                takes={k:take_prompt(f,k) for k in f["takes"]})


def image_data(root, path):
    item = local(root, path)
    need(item.is_file() and item.stat().st_size <= 8*1024**2, "missing or oversized storyboard image (8 MiB per image)")
    raw = item.read_bytes()
    if raw.startswith(b"\xff\xd8\xff"):
        kind = "jpeg"
    elif raw.startswith(b"\x89PNG\r\n\x1a\n"):
        kind = "png"
    elif raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
        kind = "webp"
    else:
        raise ValueError("use a JPEG, PNG or WebP storyboard image")
    return "data:image/"+kind+";base64,"+base64.b64encode(raw).decode("ascii")


def output(root, f, tl, proposals=()):
    board = book(f, tl)
    cards, text = [], ["# "+board["title"], board["note"], "## 全片设定", labeled(board["globals"])]
    for s, row in zip(tl, board["shots"]):
        ref = s["direction"].get("image")
        first = f["takes"][s["take"]].get("first_frame") if s.get("planned_src",s["src"])[0] == 0 else None
        path = ref or first
        label = s["direction"].get("image_label","构图参考") if ref else "候选首帧"
        card = dict(row, image=image_data(root,path) if path else None, image_label=label)
        if "last_frame" in row:
            # Display the actual two upload images, even if the shot also has a sketch.
            card.update(image=image_data(root,row["first_frame"]), image_label="素材首帧",
                        last_image=image_data(root,row["last_frame"]))
            text.append("素材首帧 · "+row["first_frame"]+"　尾帧 · "+row["last_frame"])
        card["drafts"] = [p for entry in proposals if entry["take"] == row["take"]
                          and entry["parts"][0]["shots"][0] == row["id"] for p in entry["parts"]]
        if "planned_src" in row:
            text.append("保留拍摄稿 "+span(*row["planned_src"])+"，剪辑取 "+span(*row["src"]))
        cards.append(card)
        text.extend([f'## {s["id"]} · {span(s["start"],s["end"])} · {s["take"]} / {span(*s["src"])}',
                     row["purpose"], "起始 · "+row["before"], "动作 · "+row["action"], "落点 · "+row["after"],
                     "声音 · "+row["sound"], *row["lines"], "验收 · "+row["check"],
                     "### 首帧", row["opening"], "### 动作", row["motion"]])
    for row in board["shots"]:
        for folder, key in (("stills","opening"), ("shots","motion")):
            write(local(root, "prompts/"+folder+"/"+row["id"]+".txt"), row[key])
    for k, prompt in board["takes"].items():
        first = source(f,k)[0]
        opening = still(f, first) if first["src"][0] == 0 else "\n".join([
            f'单幅首帧 · {f["ratio"]} · 无字无标志',art(f),f["world"],series.lines(f,k),f["takes"][k]["opening"]])
        write(local(root, "prompts/opening/"+k+".txt"), opening)
        text.extend(["## 素材 "+k, prompt])
    dump(root/"director.json", board)
    write(root/"director.md", "\n\n".join(t.replace("\n", "  \n").rstrip() for t in text if t)+"\n")
    import preflight
    write(root/"storyboard.html", storyboard.render(dict(board, shots=cards, rehearsal=preflight.player(f,tl))))
    return {"fields":12, "beats":sum(len(s["direction"]["beats"]) for s in tl), "illustrated":sum(bool(c["image"]) for c in cards)}


def adapt(root, f, args):
    """Offline handoff. A character limit is explicit and applies to each submitted text."""
    need("director" in f, "add a director draft in a separate project before adapting legacy footage")
    series.check(root,f)
    import mouths
    import preflight
    timeline = validate(f)
    if mouths.enabled(f) or preflight.active(root,f):
        issues = mouths.inspect(f,timeline)[0]
        need(not issues, "check dialogue before handoff: "+" / ".join(issues))
    board = book(f, timeline)
    target = args.target
    items = []
    for key, full in board["takes"].items():
        take = f["takes"][key]
        shots = [s for s in board["shots"] if s["take"] == key]
        item = dict(take=key, seconds=take["seconds"], ratio=f["ratio"], prompt=full)
        if target == "flow":
            import flow
            item = flow.package(root,f,key)
        elif target == "json":
            item["shots"] = sorted(shots, key=lambda row: row["src"][0])
        elif target == "i2v":
            need(take.get("first_frame") and local(root,take["first_frame"]).is_file(), key+" · missing first_frame")
            realism.frame(root,f,key)
            image_data(root, take["first_frame"])
            item["first"] = local(root,take["first_frame"]).name
            item["prompt"] = "以附图为第零秒，保留具体外形、空间和起始姿态，按下面的节拍运动。\n"+full
        if "last_frame" in take and target != "flow":
            if target == "i2v":
                frame_pair.check(root,f,key)
                item["prompt"] = "第一幅为首帧，第二幅为尾帧。保留支点、机位和相对尺度，按下面的节拍运动。\n"+full
            item.update(frame_pair.inspect(root,f,key))
        if args.max_chars is not None:
            length = len(item["prompt"])
            names = ", ".join(s["id"] for s in shots)
            need(0 < length <= args.max_chars,
                 f'{key} ({names}) · {length} chars > {args.max_chars}. Split at a beat or change target. Never truncate.')
        items.append(item)
    path = local(root,"adapters/"+target+".json")
    dump(path,dict(target=target, takes=items))
    return dict(target=target, takes=len(items), file="adapters/"+path.name, submitted=False)
