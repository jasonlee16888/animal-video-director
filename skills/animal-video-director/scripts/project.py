"""Project records. All time values are seconds, all paths inside a project are relative."""
import hashlib
import json
import math
import os
from contextlib import contextmanager
from pathlib import Path
import re
import shutil
import subprocess as sp
import tempfile
import series
import looks
import realism
import photography
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
LOCAL_STYLES = ("A1", "B2", "B4")
STYLES = LOCAL_STYLES + tuple(looks.LOOKS)
FORMATS = {"16:9": (1280, 720), "9:16": (720, 1280)}
MODES = ("plan", "preview", "auto")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as inp:
        for block in iter(lambda: inp.read(2**20), b""):
            h.update(block)
    return h.hexdigest()


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     delete=False) as tmp:
        tmp.write(text)
    os.replace(tmp.name, path)


def dump(path, data):
    write(path, json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def local(root, path):
    need(isinstance(path, str) and not Path(path).is_absolute(), "use project-relative paths")
    resolved = (root / path).resolve()
    need(root in resolved.parents, "path escapes project")
    return resolved


def ident(s):
    need(isinstance(s, str) and re.fullmatch("[A-Za-z0-9][A-Za-z0-9_-]{0,55}", s),
         f"invalid ID: {s}")
    return s


def number(n, label="time"):
    need(type(n) in (int, float) and math.isfinite(n) and n >= 0, f"invalid {label}")
    return n


def run(args, cwd=None):
    r = sp.run(list(map(str,args)), stdin=sp.DEVNULL, stdout=sp.PIPE,
               stderr=sp.PIPE, encoding="utf-8", errors="replace", cwd=cwd)
    if r.returncode:
        raise ValueError(f"{args[0]} failed\n{r.stderr[-2400:]}")
    return r


def probe(path, kind):
    need(path.is_file(), f"missing {path.name}")
    data = json.loads(run(["ffprobe", "-v", "error", "-protocol_whitelist", "file,pipe",
                           "-show_streams", "-show_format", "-of", "json", path]).stdout)
    stream = next((s for s in data["streams"] if s["codec_type"] == kind
                   and not s.get("disposition", {}).get("attached_pic", 0)), None)
    need(stream, f"{path.name} lacks {kind}")
    duration = float(stream.get("duration") or data["format"]["duration"])
    need(math.isfinite(duration) and duration > 0, "unknown duration")
    return stream, duration


def init(root, a):
    need(not root.exists() or not any(root.iterdir()), "choose a new or empty project folder")
    frames = []
    pilot = getattr(a, "style_pilot", None)
    treatment = getattr(a, "photography", None)
    if treatment:
        need(not pilot and not a.template and treatment in photography.PROFILES,
             "use --photography with a new A2 idea, not a preset board")
        need(not a.style or a.style == "A2", "photography requires style A2")
    if pilot:
        need(not a.style or a.style == pilot, "style conflicts with the selected pilot")
        ratio = looks.LOOKS[pilot]["ratio"]
        need(not a.ratio or a.ratio == ratio, f"pilot expects {ratio}, use --style and --idea for a new composition")
        need(not a.idea.strip(), "use --style with --idea for a custom story, or --style-pilot alone")
        sheet = looks.board(pilot)
        frames.extend(Path(t["first_frame"]).name for t in sheet["takes"].values())
    elif a.template:
        need(not a.idea.strip(), "use --story with --idea for a new brief, or --template alone")
        need(a.template in ("cinema","flow-test","overtime","five-minutes","holiday","director"),"unknown storyboard")
        sheet = load(ROOT / "references" / (a.template+".json"))
        if a.ratio:
            need(a.ratio == sheet["ratio"], "storyboard expects "+sheet["ratio"])
        if a.template=="director":
            frames = [Path(t["first_frame"]).name for t in sheet["takes"].values()]
        if a.template=="flow-test":
            name="flow-seat-first.jpg"
            frames.append(name)
            sheet["takes"]["C01"]["first_frame"]="assets/"+name
        if a.template=="cinema":
            sheet["pilot"]="C02"
        if a.template=="holiday":
            world=sheet["world"]
            series.preset(root,sheet)
            sheet["world"]=world
        if a.template in ("overtime","five-minutes"):
            series.preset(root,sheet)
        if a.template=="overtime":
            frames = [Path(t["first_frame"]).name for t in sheet["takes"].values()]
    else:
        sheet = dict(title=a.idea, style="B2", ratio="9:16", fps=24,
                     cast={}, world="", shots=[], takes={}, tracks=[], captions=[])
        if a.cast_from:
            series.inherit(root, sheet, Path(a.cast_from).resolve())
        elif getattr(a,"cast_preset",None):
            series.preset(root,sheet)
        sheet.update(style=a.style or ("A2" if treatment else sheet["style"]),ratio=a.ratio or sheet["ratio"])
    root.mkdir(exist_ok=True, parents=True)
    for folder in ("cast","assets","takes","audio","exports","prompts","archive"):
        (root/folder).mkdir(exist_ok=True)
    frame_dir = ROOT / "examples" / ("looks" if pilot or a.template=="director" else "a1")
    for name in frames:
        shutil.copyfile(frame_dir / name,root/"assets"/name)
    if "publicity" in sheet:
        dump(root/"publicity.json", sheet.pop("publicity"))
    sheet.update(mode=a.mode, sound=a.sound, brief=a.idea or sheet.get("brief",sheet["title"]))
    if getattr(a,"no_subtitles",False):
        sheet["subtitles"]=False
    if getattr(a,"story_beat",None):
        sheet["story_beat"] = a.story_beat
    if getattr(a,"speech_mode",None):
        sheet["speech"] = a.speech_mode
    if getattr(a,"story",False) and "story" not in sheet:
        import story
        sheet["story"]=story.scaffold()
        if a.ratio:
            sheet["story"]["target_ratio"]=a.ratio
    if getattr(a,"story",False) and not pilot and not a.template:
        import preflight
        sheet["preflight"]=preflight.scaffold()
        dump(root/"preflight-template.json",sheet["preflight"])
    if sheet["style"] == "A2":
        sheet["realism"] = 1
        if not pilot and not a.template:
            sheet["photography"] = treatment or photography.choose(a.idea)
    if (not pilot and not a.template and getattr(a, "cmd", None) == "new") or "director" in sheet:
        import director
        sheet.setdefault("director", director.scaffold())
        dump(root/"direction-template.json", director.template())
    dump(root/"film.json", sheet)
    dump(root/"ledger.json", {"budget":0, "jobs":{}, "media":{}})
    sources = "# Sources, permissions and adaptation boundaries\n"
    if sheet.get("story",{}).get("source"):
        src=sheet["story"]["source"]
        sources += "\n"+"\n\n".join([src["title"],src.get("url",""),src["record"],src["invention"]])+"\n"
    if a.template=="director":
        sources += "\nA2.jpg and A2-next.jpg are bundled otter studies. Candidate first frames only.\n"
    if pilot:
        method = "local animation frame" if looks.LOOKS[pilot].get("renderer") else "AI-generated study"
        for name in frames:
            sources += f"\nassets/{name} · {ratio} {method} for {sheet['title']}. Still image only.\n"
    write(root/"sources.md", sources)
    write(root/"cast"/"episode.md", "# Scene, prop state, character knowledge and last pose\n")
    result = {"created":str(root), "style":sheet["style"], "mode":a.mode}
    if "photography" in sheet:
        result["photography"] = sheet["photography"]
    return result


def validate(f, outline=False):
    from performance import check_inserts
    from speech import treatment
    treatment(f)
    photography.profile(f)
    import notices
    need(f["style"] in STYLES and f["mode"] in MODES, "invalid style or mode")
    need(f["ratio"] in FORMATS and f["fps"] in (24,25,30,48,50,60), "ratio/fps unsupported")
    need(f["sound"] in ("silent","mix"), "sound must be silent or mix")
    need(f["shots"] and f["takes"] and f["cast"] and f["world"].strip(), "fill cast/world/takes/shots first")
    for actor, info in f["cast"].items():
        ident(actor)
        need(info.strip(), "empty cast entry")
    for key, take in f["takes"].items():
        ident(key)
        if "formation" in take:
            import formation
            formation.prompt(take["formation"])
        if "native_ambience" in take:
            need("director" in f, "native_ambience requires a full director plan")
        if realism.active(f):
            realism.options(f, key)
        need(number(take["seconds"]) > 0 and take["prompt"].strip(), f"missing action for {key}")
        need(take["cast"] and all(i in f["cast"] for i in take["cast"]), f"unknown cast in {key}")
    timeline = []
    ids = set()
    total = 0
    for s in f["shots"]:
        i = ident(s["id"])
        need("planned_src" not in s,"planned_src is reserved for the edit list. Use src and edit_src")
        need(i not in ids, "duplicate shot "+i)
        ids.add(i)
        t = f["takes"][s["take"]]
        a,b = map(number, s["src"])
        need(a < b <= t["seconds"]+.00001, "source trim out of bounds "+i)
        if "edit_src" in s:
            # The director script describes the booked source. Trim only the edit.
            x,y = map(number, s["edit_src"])
            need(a <= x < y <= b, "edit_src must stay inside planned source "+i)
            s = dict(s, planned_src=s["src"], src=[x,y])
            a,b = x,y
        frames = round((b-a)*f["fps"])
        need(frames >= 1, "empty shot "+i)
        need(all(s[x].strip() for x in ("before","action","after","check")), "missing beats "+i)
        need(s["before"] != s["after"], "show a change of state in "+i)
        check_inserts(s,frames)
        if "punch" in s:
            z,x,y=map(number,s["punch"])
            need(1 <= z <= 2 and x <= 1 and y <= 1, "punch expects [zoom 1..2, left 0..1, top 0..1]")
        timeline.append(dict(s, start=total/f["fps"], end=(total+frames)/f["fps"],frames=frames))
        total += frames
    notices.validate(f,total/f["fps"])
    for tr in f["tracks"]:
        need(tr["role"] in ("voice","foley","room","score"), "unknown audio role")
        need(-80 <= float(tr.get("db",0)) <= 12, "invalid gain")
        at = number(tr["at"])
        need(at < total/f["fps"] and number(tr["seconds"]) > 0 and
             at+tr["seconds"] <= total/f["fps"]+.001, "track outside film")
        number(tr.get("in",0))
    if f["captions"]:
        for c in f["captions"]:
            if "sync" in c:
                sync = c["sync"]
                need(isinstance(sync,dict) and sync.get("shot") in ids and
                     set(sync) <= {"shot","event","offset"}, "sync needs an edited shot ID")
                if "event" in sync:
                    ident(sync["event"])
                dt=sync.get("offset",0)
                need(type(dt) in (int,float) and math.isfinite(dt), "invalid cue offset")
            if "variants" in c:
                need("sync" in c and isinstance(c["variants"],dict) and c["variants"],
                     "variants require a sync shot and at least one choice")
                for name, line in c["variants"].items():
                    ident(name)
                    need(isinstance(line,dict) and set(line)<={"text","accent","direction"}
                         and line.get("text","").strip() and line.get("accent","") in line["text"],
                         "use plain text, optional accent and direction")
        from captions import clean
        clean(f["captions"],total/f["fps"])
    if "director" in f and not outline:
        import director
        director.check(f)
        import action
        for shot in timeline:
            if "split_after" in shot["direction"]:
                list(action.phases(shot))
    return timeline


def prompt(f, key):
    if "director" in f:
        import director
        return director.take_prompt(f, key)
    t = f["takes"][key]
    cast = series.lines(f,key)
    art = looks.LOOKS.get(f["style"])
    direction = art["look"] + "\n" if art else ""
    if realism.active(f):
        direction += "\n".join(realism.directions(f, key).values()) + "\n"
    elif f["style"] == "A2":
        direction = realism.LEGACY + "\n"
    if "formation" in t:
        import formation
        direction += formation.prompt(t["formation"]) + "\n"
    return (f'{key} · {f["style"]} · {f["ratio"]} · {t["seconds"]}s · 1 take\n'
            + direction + f["world"]+"\n"+cast+"\n"+t["prompt"]+"\n"
            + "No text, no logos, no embedded sound. Maintain anatomy, prop ownership and light direction.\n")


def plan(root, f):
    series.check(root,f)
    tl = validate(f)
    for k,take in f["takes"].items():
        if "last_frame" in take:
            import frame_pair
            frame_pair.inspect(root,f,k)
    for k in f["takes"]:
        write(root/"prompts"/(k+".txt"), prompt(f,k))
        if "director" not in f and photography.profile(f):
            write(local(root, "prompts/opening/"+k+".txt"), photography.opening(f,k))
    dump(root/"edit.json",tl)
    body = ["# "+f["title"], "", f'{f["style"]} / {f["ratio"]} / {tl[-1]["end"]:.2f} s',""]
    for s in tl:
        body.extend([f'## {s["id"]}   {s["start"]:.2f}–{s["end"]:.2f} s   /   {s["take"]}',"",
                     s["before"]+" → "+s["action"]+" → "+s["after"],"",s["check"],""])
    if realism.active(f):
        body.extend(realism.board(f))
    if f.get("sound_note") and f["sound"] == "mix":
        body.extend(["## Sound direction", "", f["sound_note"], ""])
    if f["captions"]:
        body.extend(["## Subtitle cues",""])
        for c in f["captions"]:
            body.append(f'{c["start"]:.2f}–{c["end"]:.2f} s · {c.get("position","bottom")} · {c["text"]}\n')
    # Rebuilt from the current edit. Dry recordings stay separate from this draft.
    import speech
    lines, sound = speech.plan(f,tl)
    dump(root/"voice-plan.json",lines)
    dump(root/"sound-plan.json",sound)
    body.extend(["## 配音安排 · "+sound["mode"], "", sound["reason"], sound["direction"], ""])
    body.extend("- "+note for note in sound["checks"])
    summary={"shots":len(tl),"seconds":tl[-1]["end"],"takes":len(f["takes"]),
             "requested_source_seconds":sum(t["seconds"] for t in f["takes"].values())}
    if "story" in f:
        import story
        report=story.assess(root,f,tl,write=True)
        summary["story"]=report["state"]
        summary["issues"]=report["issues"]
        body.extend(["","## 剧本复核", "", f["brief"], ""])
        body.extend(str(f["story"].get(k,"")) for k in ("goal","hook","payoff","sound"))
        body.extend(["","## 分镜承接",""])
        body.extend(f'- {edge.get("from")} → {edge.get("to")}  {edge.get("why")}'
                    for edge in f["story"].get("links",[]))
        body.extend(["", " ".join(report["issues"]+report["notes"])])
    if "director" in f:
        import director
        import action
        proposals=action.build(root,f,tl,body)
        summary["action_plans"]=len(proposals)
        summary["director"]=director.output(root,f,tl,proposals)
        body.extend(["","[图文分镜](storyboard.html) · [完整导演稿](director.md)",""])
    if (root/"beats.json").is_file():
        import beats
        summary["beats"]=beats.build(root, f, load(local(root,"beats.json")), tl)
        body.extend(["", "## 反应、声音和字幕", "", "[看节拍表](beat-plan.json)", ""])
        body.extend("- "+message for message in summary["beats"]["issues"])
    elif len(lines) > 1:
        import beats
        warnings = beats.automatic(f,tl)
        if warnings:
            summary["casting_notes"] = warnings
            body.extend(["", "## 分角色试听", ""] + ["- "+note for note in warnings])
    import mouths
    import preflight
    if preflight.active(root,f) or mouths.enabled(f):
        report=preflight.assess(root,f,tl,write=True,planned=True)
        summary["preflight"]=report["state"]
        summary.setdefault("issues",[]).extend(report["issues"])
        summary["preflight_notes"]=report["notes"]
        body.extend(["", "## 开拍前复核", "", "[前三秒](opening.txt) · [只看动作](silent.txt) · "
                     "[预演报告](preflight-check.json)", ""])
        if "director" in f:
            body.append("[只放开场](storyboard.html#opening) · [按时间走一遍](storyboard.html#rehearsal)")
        if report["exchanges"]:
            body.extend(["", "## 搭档的动作和回应", ""])
            for scene in report["exchanges"]:
                body.append(f'### {scene["start"]:g}–{scene["end"]:g} 秒 · {scene["situation"]}')
                for actor,role in zip(scene["actors"], ("action","reply")):
                    beat = scene[role]
                    body.append(f'- {beat["start"]:g} 秒 · {beat["shot"]} · {actor} · {beat["text"]}')
                body.extend(["- 声音 · "+scene["sound"], ""])
        body.extend("- "+item for item in report["issues"]+report["notes"])
    write(root/"board.md","\n".join(body))
    return summary


@contextmanager
def lock(root):
    file = root/".avd-lock"
    try:
        file.touch(exist_ok=False)
    except FileExistsError:
        raise ValueError("Project locked. Check for another process and reconcile jobs before clearing the lock.")
    try:
        yield
    finally:
        file.unlink(missing_ok=True)


def status(f,l):
    spend = sum(j["credits"] for j in l["jobs"].values() if j["state"] != "void")
    unknown = [i for i,j in l["jobs"].items() if j["state"] in ("held","submitted","uncertain")]
    count=sum(j["state"]!="void" for j in l["jobs"].values())
    return dict(budget=l["budget"],occupied=spend,unresolved=unknown,
                generations=count,max_generations=l.get("max_generations"),
                missing=[k for k in f["takes"] if k not in l["media"]],mode=f["mode"])


def fingerprint(f, key):
    t = f["takes"][key]
    data = prompt(f,key)
    if "first_frame" in t or "resolution" in t:
        data += json.dumps([t.get("first_frame"),t.get("resolution")])
    if "last_frame" in t:
        data += json.dumps(["last_frame", t["last_frame"]])
    return hashlib.sha256(data.encode()).hexdigest()


def job(root, f, a):
    l = load(root/"ledger.json")
    info = status(f,l)
    if a.cmd == "status":
        info["recheck"] = [k for k,m in l["media"].items()
            if k not in f["takes"] or fingerprint(f,k)!=m["plan"] or not local(root,m["path"]).exists()]
        return info
    if a.cmd == "budget":
        need(number(a.amount,"budget") >= info["occupied"], "budget below occupied credits")
        if a.max_generations is not None:
            need(a.max_generations >= info["generations"], "generation cap below committed count")
            l["max_generations"]=a.max_generations
        l["budget"] = a.amount
    elif a.cmd == "hold":
        series.check(root,f)
        validate(f)
        need(f["mode"] != "plan", "planning mode cannot generate")
        import story
        story.require(root,f)
        need(a.take in f["takes"] and ident(a.id) not in l["jobs"], "unknown take or duplicate job ID")
        need(not info["unresolved"], "reconcile the in-flight job before another submission")
        need(info["max_generations"] is None or info["generations"] < info["max_generations"],
             "generation limit reached")
        need(number(a.credits,"quote")+info["occupied"] <= l["budget"], "over budget")
        need(a.take not in l["media"] or a.retake, "already imported, use --retake for an intentional retry")
        realism.frame(root, f, a.take)
        if "last_frame" in f["takes"][a.take]:
            import frame_pair
            frame_pair.check(root, f, a.take)
        l["jobs"][a.id] = dict(state="held",time=now(),take=a.take,credits=a.credits,
                             model=a.model,plan=fingerprint(f,a.take),history=[])
    elif a.cmd == "job":
        j = l["jobs"][a.id]
        valid = {"held":{"submitted","uncertain","void","spent"},
                 "submitted":{"uncertain","spent","void"}, "uncertain":{"submitted","spent","void"}}
        need(a.state in valid.get(j["state"],set()), "invalid transition")
        need(a.note.strip(), "record task reference or billing evidence")
        j["history"].append([now(),a.state,a.note])
        j["state"] = a.state
    elif a.cmd == "ingest":
        validate(f)
        t = f["takes"][a.take]
        src = Path(a.file).resolve()
        suffix = src.suffix.lower()
        if not suffix:
            # Some supported browser downloads use a bare UUID.
            with src.open("rb") as inp:
                need(inp.read(12)[4:8]==b"ftyp", "expected an MP4 file")
            suffix = ".mp4"
        need(suffix in (".mp4",".mkv",".mov",".webm",".m4v"),"unsupported container")
        s,d = probe(src,"video")
        width,height = FORMATS[f["ratio"]]
        need(abs((s["width"]/s["height"])/(width/height)-1)<.018, "recompose for the chosen aspect ratio")
        need(d+.5/f["fps"] >= max((x["src"][1] for x in f["shots"] if x["take"]==a.take),default=0),
             "source too short for planned trim")
        run(["ffmpeg","-v","error","-xerror","-protocol_whitelist","file,pipe","-i",src,
             "-map","0:v:0","-f","null","-"])
        sha = digest(src)
        for k,m in l["media"].items():
            need(k==a.take or sha!=m["sha256"],"duplicate media, reuse the same take in shots")
        if a.job:
            j = l["jobs"][a.job]
            need(j["take"]==a.take and j["state"] in ("submitted","uncertain","spent")
                 and j["plan"]==fingerprint(f,a.take), "job or version mismatch")
            j["state"] = "spent"
            j["history"].append([now(),"received",sha])
        old = l["media"].get(a.take)
        if old and old["sha256"]!=sha:
            need(a.replace,"use --replace to archive the previous version")
            l.setdefault("previous",[]).append([a.take,old])
        rel = "takes/"+a.take+"-"+sha[:16]+suffix
        dst = local(root,rel)
        if not dst.exists():
            shutil.copyfile(src,dst)
        need(digest(dst)==sha,"media integrity error")
        l["media"][a.take] = dict(path=rel,sha256=sha,plan=fingerprint(f,a.take),
                                 job=a.job,seconds=d,width=s["width"],height=s["height"])
    dump(root/"ledger.json",l)
    return status(f,l)
