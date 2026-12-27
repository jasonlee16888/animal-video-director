"""Build an audience-only reading, then bind a director's assessment to this draft."""
import hashlib
import json
from pathlib import Path
import project as p
import speech


def add_commands(sub):
    q = sub("story", "prepare a cold reading or record an assessment of the current draft")
    q.add_argument("--review", type=Path, metavar="FILE", help="filled copy of reading-form.json")


def scaffold():
    return dict(goal="", hook="", payoff="", sound="", constraints=[], links=[])


def requested(f):
    return "story" in f


def key(f):
    # Editorial/voice evidence survives conform, billing and switching plan to preview.
    data = {k:v for k,v in f.items() if k not in ("mode","tracks","pilot","publicity")}
    # Recording alignment can adjust the release of a spoken line.
    data["captions"]=[{k:v for k,v in c.items() if k!="end" or not c.get("spoken",True)}
                      for c in f["captions"]]
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def filled(value):
    return isinstance(value,str) and value.strip() not in ("", "...", "…", "TBD", "TODO", "待填")


def contract(f):
    mode = speech.treatment(f)[0]
    return dict(voice=mode not in ("silent","wordless"), subtitles=f.get("subtitles",True),
                ambience=f["sound"]=="mix" and f["story"].get("ambience",True))


def inspect(f, timeline):
    st = f["story"]
    p.need(isinstance(st,dict), "story must be an object")
    p.need(type(f.get("subtitles",True)) is bool, "subtitles must be a boolean")
    issues, notes = [], []
    if not filled(f.get("brief")):
        issues.append("保留原始输入或授权素材摘要，补全 brief")
    for field in ("goal","hook","payoff"):
        if not filled(st.get(field)):
            issues.append("补全 story."+field)
    if f["sound"]=="mix" and not filled(st.get("sound")):
        issues.append("写出要听见的声音及对应动作 story.sound")
    if not isinstance(st.get("constraints"),list) or not all(map(filled,st["constraints"])):
        issues.append("用 story.constraints 列出用户明确要求，无附加约束可填空列表")
    p.need(type(st.get("ambience",True)) is bool,"ambience must be a boolean")
    p.need(isinstance(st.get("links",[]),list),"story.links must be a list")
    p.need(isinstance(st.get("required_lines",[]),list),"story.required_lines must be a list")
    if "source" in st:
        src=st["source"]
        p.need(isinstance(src,dict),"story.source must be an object")
        if not all(filled(src.get(k)) for k in ("title","record","invention")):
            issues.append("写明出处、原文依据和戏剧化增补")
        used=src.get("shots")
        if not isinstance(used,list) or not used or not all(map(filled,used)) or not set(used)<={s["id"] for s in timeline}:
            issues.append("把来源映射到有效镜号 story.source.shots")
    if "target_ratio" in st and st["target_ratio"] != f["ratio"]:
        issues.append("成片画幅与 story.target_ratio 不符，核对原始要求")
    if "target_seconds" in st:
        target = p.number(st["target_seconds"],"target seconds")
        if abs(target-timeline[-1]["end"]) > .5/f["fps"]:
            issues.append(f"成片长度与指定的 {target:g} 秒不符")
    ids = {s["id"]:i for i,s in enumerate(timeline)}
    linked = set()
    for edge in st.get("links",[]):
        p.need(isinstance(edge,dict), "each story link needs from, to and why")
        a,b = edge.get("from"),edge.get("to")
        if a not in ids or b not in ids or ids[a]>=ids[b] or not filled(edge.get("why")):
            issues.append(f"检查 {a} → {b} 的镜号、先后与原因")
        else:
            linked.add(b)
    seen = set()
    for i,s in enumerate(timeline):
        name = s["id"]
        if i and name not in linked:
            issues.append(name+" 缺承接前镜的原因或信息")
        if not filled(s.get("screen")):
            issues.append(name+" 缺观众实际能看到或听到的内容 screen")
        elif s["screen"] in seen:
            notes.append(name+" 和前面画面相同，确认有意重复及变化")
        seen.add(str(s.get("screen")))
    if timeline[0]["end"]>3:
        notes.append("首镜长于三秒，检查前三秒内能否看到关键动作")
    for take in f["takes"]:
        if not any(s["take"]==take for s in timeline):
            notes.append(take+" 没进剪辑，核对是否需要拍摄")
    lines = [c["text"] for c in f["captions"] if f.get("subtitles",True) or c in speech.spoken(f)]
    for line in st.get("required_lines",[]):
        if not filled(line) or line not in lines:
            issues.append("缺用户要求原样保留的台词或字幕 "+str(line))
    contract_ = contract(f)
    if contract_["voice"] and not speech.spoken(f):
        issues.append("补齐分角色台词。明确要求无配音时设 speech 为 wordless")
    if contract_["subtitles"] and not lines:
        issues.append("补齐字幕。要求无字幕时设 subtitles 为 false")
    for c in f["captions"]:
        length = c["end"]-c["start"]
        if len(c["text"].replace(" ",""))/length > 7 and any("\u4e00"<=x<="\u9fff" for x in c["text"]):
            notes.append(f'{c["start"]:g} 秒的字幕偏密，按正常语速试读')
    return issues,notes


def reading(f, timeline):
    # No title, brief, director's annotations, intended meaning, answers or production prompts.
    events = [(s["start"],0,s.get("screen","")) for s in timeline]
    voiced = speech.spoken(f)
    voices = {}
    for c in f["captions"]:
        if c in voiced or f.get("subtitles",True):
            who = voices.setdefault(c.get("speaker","lead"),"声音"+str(len(voices)+1)) if c in voiced else "字幕"
            events.append((c["start"],1,(who+"  " if who else "")+c["text"]))
    for c in f.get("notices",[]):
        events.append((c["start"],2,c["clock"]+" "+c["sender"]+" "+c.get("text","")))
        if "reply" in c:
            events.append((c["reply_at"],2,c["reply"]))
    return "\n".join(f"{t:05.2f}   {line}" for t,_,line in sorted(events,key=lambda x:x[:2]))+"\n"


def assess(root,f,timeline,review=None,write=False):
    p.need(requested(f),"add story to film.json or start with new --story")
    errors,notes=inspect(f,timeline)
    digest=key(f)
    path=root/"story-review.json"
    old=p.load(path) if path.exists() else {}
    form=dict(draft=digest,method="",goal="",change="",ending="",gap="",verdict="")
    if review is not None:
        p.need(not errors, "fix story-check.json before review: "+" / ".join(errors))
        old=p.load(review)
        p.need(old["draft"]==digest, "stale reading, rerun story on this draft")
        p.need(old["method"] in ("independent","self","viewer"),"method: independent, self or viewer")
        p.need(old["verdict"] in ("pass","revise"),"verdict: pass or revise")
        p.need(all(filled(old[k]) for k in ("goal","change","ending")), "record the actual retelling")
        p.need(isinstance(old["gap"],str) and (filled(old["gap"]) if old["verdict"]=="revise" else not old["gap"].strip()),
               "revise needs a concrete gap, pass requires no unresolved gap")
        old["gap"]=old["gap"].strip()
        p.dump(path,{k:old[k] for k in form})
    current=(old.get("draft")==digest and old.get("method") in ("independent","self","viewer")
             and old.get("verdict") in ("pass","revise")
             and all(filled(old.get(k)) for k in ("goal","change","ending"))
             and (old["verdict"]!="pass" or old.get("gap")==""))
    state="fix" if errors else old["verdict"] if current else "stale" if old else "unread"
    result=dict(state=state,draft=digest,issues=errors,notes=notes,delivery=contract(f),
                method=old.get("method") if current else None,gap=old.get("gap") if current else None,
                reading="screen.txt",form="reading-form.json")
    if write:
        p.write(root/"screen.txt",reading(f,timeline))
        p.dump(root/"reading-form.json",form)
        p.dump(root/"story-check.json",result)
    return result


def check(root,f):
    if requested(f):
        report=assess(root,f,p.validate(f))
        if report["state"]!="pass":
            return dict(action="story-review",allow_click=False,**report)
    import preflight
    return preflight.gate(root,f)


def require(root,f):
    problem=check(root,f)
    if problem:
        raise ValueError(problem["action"]+": "+problem["state"]+" · review before shooting or final delivery")


def delivery(root,f,args):
    if args.preview or args.mute:
        return False
    require(root,f)
    if not requested(f):
        return False
    rules=contract(f)
    if rules["voice"]:
        p.need(not args.wordless,"story requires voice, use --compare or revise speech direction")
    if rules["subtitles"]:
        p.need(args.burn is not False,"story requires subtitles, clean master is included")
    else:
        p.need(not args.burn,"subtitles disabled in film.json")
    if rules["ambience"]:
        p.need(any(t["role"] in ("foley","room") for t in f["tracks"]),
               "missing room or foley, align the approved sound bed first")
    return rules["voice"]
