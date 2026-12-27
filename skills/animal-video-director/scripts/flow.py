"""Local side of a single-flight Flow shoot. The host controls the signed-in browser."""
import re
import frame_pair
import series
import realism
import dailies
import performance
from argparse import Namespace
from pathlib import Path
from project import (digest, dump, fingerprint, ident, job, load, local, need, now,
                     number, probe, prompt, status, validate)


def add_commands(sub):
    sub("flow", "get the next browser, recovery, review or finishing action")
    p = sub("flow-pair", "record observations from both Start and End reference images")
    p.add_argument("take")
    p.add_argument("--support", required=True, help="contact or other reference shared by both frames")
    p.add_argument("--camera", required=True, help="compare viewpoint, horizon and composition")
    p.add_argument("--scale", required=True, help="compare size against a visible landmark")
    p.add_argument("--decision", choices=("match","revise"), default="match")
    p = sub("flow-arm", "reserve a verified quote once, just before the browser click")
    p.add_argument("id")
    p.add_argument("quote", type=Path, help="JSON returned by the live browser check")
    p.add_argument("--model", required=True, help="authorized model displayed by Flow")
    p.add_argument("--limit", required=True, type=float, help="approved maximum per take")
    p = sub("flow-receive", "accept the original downloaded video, including extensionless files")
    p.add_argument("id")
    p.add_argument("file", type=Path)
    p = sub("flow-watch", "record actual action and an editorial decision against this exact file")
    p.add_argument("take")
    p.add_argument("decision", choices=("keep","adapt","revise"))
    p.add_argument("--at", type=float, required=True, help="observed contact or turn in source seconds")
    p.add_argument("--beat", help="visible action key for authored dialogue alternatives")
    p.add_argument("--event", action="append", default=[], metavar="NAME=SECONDS",
                   help="additional named action in source time, repeat as needed")
    p.add_argument("--picture", type=Path, help="optional timing-matched picture composite for this take")
    p.add_argument("--note", required=True, help="visible result and planned edit")


def order(f):
    used = list(dict.fromkeys(s["take"] for s in f["shots"]))
    first = f.get("pilot", used[0])
    need(first in used, "pilot must be an edited take")
    sequence = [first] + [k for k in used if k != first]
    return sequence[:1] if f["mode"] == "preview" else sequence


def package(root, f, key):
    series.check(root,f)
    t = f["takes"][key]
    image = t.get("first_frame")
    spec = dict(take=key, prompt=" ".join(prompt(f,key).split()), seconds=t["seconds"],
                ratio=f["ratio"], resolution=t.get("resolution","720p"), outputs=1, first=None)
    if frame_pair.ambience(t):
        need("请输出无声画面" not in spec["prompt"] and "No text, no logos, no embedded sound." not in spec["prompt"],
             "remove the silent instruction before requesting native_ambience")
    if "last_frame" in t:
        spec.update(frame_pair.inspect(root,f,key))
    elif image:
        path = local(root, image)
        need(path.is_file() and path.suffix.lower() in (".jpg",".jpeg",".png",".webp"),
             "check the start-frame file")
        spec.update(first=path.name, image_sha256=digest(path))
    return spec


def issue_step(root, f, ledger, key):
    m = ledger["media"][key]
    raw = dailies.check(root,f,ledger,key)
    if realism.active(f) and not raw:
        return dict(action="recheck", take=key, allow_click=False,
                    note="Record A2 observations with dailies --review before continuing.")
    if "picture" in m:
        check = dailies.check(root,f,ledger,key,picture=True)
        if not check and (realism.active(f) or (raw and raw["issues"])):
            return dict(action="inspect-picture",take=key,allow_click=False,
                        note="Record dailies --picture --review for the repair")
    else:
        check = raw
    if check:
        left = performance.coverage(f,key,check)
        if check["decision"]=="revise" or left:
            return dict(action="revise",take=key,issues=left or check["issues"],allow_click=False,
                        note="Resolve the visual review. Inspect again after a cut or a local repair.")
        if check["decision"]=="adapt" and m.get("observed",{}).get("decision")!="adapt":
            return dict(action="revise",take=key,allow_click=False,note="Record the adaptation with flow-watch")
    return None


def next_step(root, f, ledger, render=False):
    validate(f)
    info = status(f,ledger)
    if info["unresolved"]:
        return dict(action="recover", jobs=info["unresolved"], allow_click=False)
    series.check(root,f)
    if f["mode"] == "plan":
        return dict(action="plan", allow_click=False)
    for k in order(f):
        m = ledger["media"].get(k)
        if not m:
            billed = [key for key,j in ledger["jobs"].items() if j["take"]==k and j["state"]=="spent"]
            if billed:
                return dict(action="recover", jobs=billed, allow_click=False)
            if info["max_generations"] is not None and info["generations"] >= info["max_generations"]:
                return dict(action="generation-limit", take=k, allow_click=False)
            import story
            issue = story.check(root,f)
            if issue:
                return issue
            ready = dict(action="prepare", spec=package(root,f,k), allow_click=False,
                         remaining=info["budget"]-info["occupied"])
            if realism.active(f) and ready["spec"]["first"]:
                stage, _ = realism.options(f, k)
                ready["frame_check"] = dict(state=realism.STATES[stage][0],
                                             command=f"frame-check PROJECT {k}")
            if ready["spec"].get("last"):
                ready["pair_check"] = dict(command=f"flow-pair PROJECT {k} --support ... --camera ... --scale ...",
                                            order=["Start", "End"])
            return ready
        src = local(root,m["path"])
        if "picture" in m:
            pic = local(root,m["picture"]["path"])
            if not pic.is_file() or digest(pic)!=m["picture"]["sha256"]:
                return dict(action="inspect-change",take=k,kind="picture",allow_click=False)
        if (m["plan"] != fingerprint(f,k) or not src.is_file() or digest(src)!=m["sha256"]):
            return dict(action="inspect-change",take=k,allow_click=False)
        review = m.get("observed",{})
        if review.get("sha256")!=m["sha256"]:
            try:
                scan = dailies.scan(root,f,ledger,k)
            except (ValueError,OSError) as exc:
                scan = {"warning":str(exc), "action":"Inspect the actual source manually and record visual evidence."}
            import mouths
            checks = [s["check"] for s in f["shots"] if s["take"]==k]
            if mouths.enabled(f):
                for line in mouths.for_take(f,k):
                    checks.append(line["check"])
            return dict(action="watch", take=k, file=str(src), seconds=m["seconds"], dailies=scan,
                        checks=checks,allow_click=False)
        if review["decision"]=="revise":
            return dict(action="revise",take=k,note=review["note"],allow_click=False)
        try:
            problem = issue_step(root,f,ledger,k)
        except dailies.StaleReview as exc:
            return dict(action="recheck",take=k,note=str(exc),allow_click=False)
        if problem:
            return problem
    if not render and any("sync" in c for c in f["captions"]):
        try:
            _, updates = performance.matched(root,f,ledger)
        except (KeyError,ValueError) as exc:
            return dict(action="follow", note=str(exc), allow_click=False)
        if updates:
            return dict(action="follow",changes=updates,allow_click=False)
    if f["mode"]=="auto":
        import story
        issue = story.check(root,f)
        if issue:
            return issue
    last = ledger.get("flow_export")
    if last and not render:
        directory = local(root,"exports/"+ident(last["version"]))
        if (directory/"film.json").is_file() and load(directory/"film.json")==f and last["media"]==sources(f,ledger):
            for name, sha in last["files"].items():
                path=local(directory,name)
                if not path.is_file() or digest(path)!=sha:
                    return dict(action="inspect-export", path=str(path), allow_click=False)
            return dict(action="review-export", directory=str(directory), allow_click=False)
    return dict(action="finish-preview" if f["mode"]=="preview" else "finish",
                takes=order(f), allow_click=False)


def sources(f, ledger):
    return {key:[m["sha256"],m.get("picture",{}).get("sha256")]
            for key,m in ledger["media"].items() if key in order(f)}


def process(root, f, a):
    ledger = load(root/"ledger.json")
    if a.cmd=="flow-pair":
        validate(f)
        return frame_pair.check(root,f,a.take,a)
    if a.cmd=="flow":
        return next_step(root,f,ledger)
    if a.cmd=="flow-arm":
        step = next_step(root,f,ledger)
        need(step["action"]=="prepare","resolve the current step first: "+step["action"])
        spec = step["spec"]
        q = load(a.quote)
        need(q["spec"]==spec and q["ready"] is True, "stale or incomplete composer check")
        model = a.model.strip()
        need(model and model==q["model"] and len(model)<=80 and not re.search(r'[:/\n]',model),
             "model changed or invalid")
        charge = number(q["credits"],"quoted credits")
        need(charge<=number(a.limit,"per-take limit"), "quote exceeds approved per-take limit")
        need(number(ledger["budget"],"approved budget") >= charge + status(f,ledger)["occupied"],
             "over budget")
        key = spec["take"]
        if spec.get("last"):
            record = frame_pair.check(root,f,key)
            need(all(record[k] == spec[k] for k in ("first","last","image_sha256","last_image_sha256")),
                 "frame pair changed during preflight")
        # Persist before releasing the click instruction. A crash on either side is ambiguous.
        job(root,f,Namespace(cmd="hold",id=a.id,take=key,credits=charge,model=model,retake=False))
        job(root,f,Namespace(cmd="job",id=a.id,state="uncertain",note="Flow click reserved, verify history before resuming"))
        return dict(action="submit-once", id=a.id, spec=spec, model=model, credits=charge)
    if a.cmd=="flow-receive":
        rec = ledger["jobs"][ident(a.id)]
        key = rec["take"]
        need(rec["state"] in ("submitted","uncertain","spent"), "confirm the submitted job")
        prior = ledger["media"].get(key)
        if prior:
            need(prior["job"]==a.id and prior["sha256"]==digest(a.file),
                 "take already exists, review the intended replacement")
            return next_step(root,f,ledger)
        stream,duration = probe(a.file.resolve(),"video")
        need(abs(duration-f["takes"][key]["seconds"])<=max(.05,1/f["fps"]),
             "unexpected download duration, check result and trim plan")
        expected = f["takes"][key].get("resolution","720p")
        need(str(min(stream["height"],stream["width"]))+"p" == expected,
             "wrong downloaded resolution, choose Original size")
        job(root,f,Namespace(cmd="ingest",take=key,file=a.file,job=a.id,replace=False))
    elif a.cmd=="flow-watch":
        key = ident(a.take)
        m = ledger["media"][key]
        need(m["plan"]==fingerprint(f,key) and digest(local(root,m["path"]))==m["sha256"],
             "inspect changed source before reviewing")
        need(number(a.at)<m["seconds"] and a.note.strip(), "give a source timestamp and an observation")
        if a.picture:
            import shutil
            pic = a.picture.resolve()
            stream, seconds = probe(pic,"video")
            need(pic.suffix.lower()==".mp4" and (stream["width"],stream["height"])==(m["width"],m["height"])
                 and abs(seconds-m["seconds"])<.51/f["fps"],"match source size and timing")
            sha = digest(pic)
            rel = "takes/"+key+"-picture-"+sha[:16]+".mp4"
            dest = local(root,rel)
            if not dest.exists():
                shutil.copyfile(pic,dest)
            need(digest(dest)==sha, "picture copy changed")
            m["picture"] = dict(path=rel,sha256=sha)
        observed = dict(decision=a.decision, at=a.at, note=a.note, sha256=m["sha256"], time=now())
        if a.beat:
            observed["beat"] = ident(a.beat)
        if a.event:
            observed["events"] = performance.events(a.event,m["seconds"])
        if "observed" in m:
            m.setdefault("observations",[]).append(m["observed"])
        m["observed"] = observed
        dump(root/"ledger.json",ledger)
    return next_step(root,f,load(root/"ledger.json"))


def finish(root, f, a):
    """Render only watched footage. Keep private project files out of the delivery kit."""
    from finish import cut
    from conform import conform
    from project import plan
    import speech
    import tempfile
    from zipfile import ZipFile, ZIP_DEFLATED
    ledger = load(root/"ledger.json")
    step = next_step(root, f, ledger, render=True)
    need(step["action"] in ("finish","finish-preview"), "resolve Flow step: "+step["action"])
    target = local(root, "exports/"+ident(a.version))
    need(not target.exists(), "choose a fresh version name")
    preview = f["mode"]=="preview"
    shots = [s for s in f["shots"] if s["take"] in step["takes"]]
    if preview:
        start, end = [f["shots"].index(s) for s in (shots[0],shots[-1])]
        need(end-start+1==len(shots), "select a contiguous pilot in film.json or cut an explicit range")
    warnings = []
    performance.check_sync(root,f,ledger)
    recordings = a.speech or a.voice_map or a.voice
    if a.wordless or speech.wants_beds(f):
        need(not recordings, "cannot combine voice recordings with a wordless mix")
        need(not a.compare, "comparison needs a voiced cut")
    need(not a.compare or f["sound"]=="mix", "comparison needs a sound mix")
    if a.compare:
        need(recordings or any(t["role"]=="voice" for t in f["tracks"]),
             "comparison needs a voice track")
    if not (a.speech or a.voice_map):
        plan(root,f)
    if recordings or getattr(a,"effects",None) or any(getattr(a,k) is not None for k in ("native_db","score","foley","room")):
        warnings = conform(root,f,a)["warnings"]
        f = load(root/"film.json")
    mode = speech.treatment(f)[0]
    if a.wordless and mode != "silent":
        mode = "wordless"
    options = Namespace(version=a.version, wordless=a.wordless, compare=a.compare, preview=(shots[0]["id"]+":"+shots[-1]["id"]) if preview else None,
        hd=a.hd, mute=False, require_voice=mode not in ("silent","wordless"),
        burn=False if a.sidecars else (True if a.captioned else None), cover=a.cover, font=a.font)
    result = cut(root,f,options)
    result["speech_mode"] = mode
    result["audio_warnings"] = warnings
    if "captioned" in result:
        with tempfile.TemporaryDirectory(dir=target) as td:
            archive = Path(td)/"edit-kit.zip"
            with ZipFile(archive,"x",compression=ZIP_DEFLATED) as bundle:
                if "wordless" in result:
                    bundle.write(result["wordless"], "wordless.mp4")
                for key in ("path","srt","ass"):
                    file = Path(result[key])
                    bundle.write(file,"clean"+file.suffix)
            with ZipFile(archive) as bundle:
                need(bundle.testzip() is None,"failed to verify edit kit")
            archive.replace(target/archive.name)
            result["kit"] = str(target/archive.name)
    files = [Path(result[k]) for k in ("path","captioned","srt","ass","kit","notices","wordless") if k in result]
    ledger["flow_export"] = dict(version=a.version, media=sources(f,ledger),
                                 files={file.name:digest(file) for file in files})
    dump(root/"ledger.json",ledger)
    if not preview and not a.no_publicity:
        import publicity
        try:
            result["publicity"] = publicity.build(root,f,Namespace(version=a.version,edition="auto",font=a.font))
        except (ValueError,TypeError,KeyError,OSError,AttributeError) as exc:
            result["publicity_warning"] = f"Master saved. Check publicity.json and run publicity separately. {exc}"
    result["review"] = "check picture and listen to the export before delivery"
    return result
