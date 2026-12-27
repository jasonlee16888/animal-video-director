"""Match authored alternatives and cue times to the actions in an actual take."""
import math
from copy import deepcopy
from project import digest, dump, fingerprint, ident, load, local, need, number, plan, validate


def add_commands(sub):
    q = sub("follow", "map reviewed source actions to dialogue, captions and the current edit")
    q.add_argument("--apply", action="store_true", help="write the validated changes before recording")


def events(tokens, seconds):
    result = {}
    for token in tokens:
        label, _, value = token.partition("=")
        ident(label)
        need(label not in result and value, "give each event once as NAME=SECONDS")
        t = number(float(value))
        need(t < seconds, "event outside take")
        result[label] = t
    return result


def matched(root, f, ledger):
    tl = {s["id"]:s for s in validate(f)}
    used = list(tl.values())
    active = f.get("pilot",used[0]["take"]) if f["mode"]=="preview" else None
    changes = []
    proposal = deepcopy(f)
    checked = set()
    for n, cue in enumerate(proposal["captions"], 1):
        if "sync" not in cue:
            need("variants" not in cue, "variants require a sync shot")
            continue
        sync = cue["sync"]
        need(isinstance(sync,dict) and set(sync) <= {"shot","event","offset"}
             and sync.get("shot") in tl, "sync needs an edited shot ID")
        shot = tl[sync["shot"]]
        take = shot["take"]
        if active and take != active:
            continue
        media = ledger["media"].get(take, {})
        seen = media.get("observed", {})
        need(seen.get("decision") in ("keep","adapt") and seen.get("sha256")==media.get("sha256")
             and media.get("plan")==fingerprint(f,take), "watch current take "+take+" before follow")
        if take not in checked:
            for m in (media,media.get("picture")):
                if m:
                    need(digest(local(root,m["path"])) == m["sha256"], "take changed "+take)
            checked.add(take)
        beat = seen.get("beat")
        event = sync.get("event")
        if event is not None:
            ident(event)
            need(event in seen.get("events",{}), "mark event "+event+" on "+take+" with flow-watch --event")
            t = seen["events"][event]
        else:
            t = seen["at"]
        need(shot["src"][0] <= number(t) < shot["src"][1], "event outside trim for "+shot["id"])
        offset = sync.get("offset", 0)
        need(type(offset) in (int,float) and math.isfinite(offset), "invalid cue offset")
        at = shot["start"] + t - shot["src"][0]
        before = deepcopy(cue)
        if "variants" in cue:
            options = cue["variants"]
            need(beat in options, "select a visible --beat on "+take+" or author a matching line")
            line = options[beat]
            need(isinstance(line,dict) and set(line)<={"text","accent","direction"}
                 and line.get("text","").strip(), "use plain text, optional accent and direction")
            cue.update(text=line["text"], accent=line.get("accent",""), direction=line.get("direction",""))
        cue["start"] = round(at+offset, 6)
        cue["end"] = round(cue["start"] + before["end"]-before["start"], 6)
        need(0 <= cue["start"] < cue["end"] <= max(s["end"] for s in tl.values())+.000001,
             f"cue {n} moved outside film, adjust offset or take")
        if cue != before:
            changes.append(dict(cue=n,shot=shot["id"],at=round(at,6),direction=cue.get("direction",""),
                                before=[before["start"],before["text"]],
                                after=[cue["start"],cue["text"]]))
    validate(proposal)
    return proposal, changes


def follow(root, f, a):
    import series
    series.check(root,f)
    proposal, changes = matched(root, f, load(root/"ledger.json"))
    if a.apply:
        if changes:
            need(not f["tracks"],"use follow before mixing, preserve the previous cut and realign the tracks")
            backup = local(root,"archive/before-follow-"+digest(root/"film.json")[:16]+".json")
            if not backup.exists():
                dump(backup,f)
            dump(root/"film.json",proposal)
        plan(root,proposal)
    return dict(changes=changes, applied=a.apply, note="Check delivery, pauses, foley and any changed lines before mixing.")


def check_sync(root, f, ledger):
    if any("sync" in c or "variants" in c for c in f["captions"]):
        _, changes = matched(root, f, ledger)
        need(not changes, "dialogue no longer matches reviewed actions, check follow before recording")


def coverage(f, key, report):
    """Return outstanding source intervals after trims or explicit detail inserts."""
    unresolved = []
    for issue in report.get("issues", []):
        for shot in f["shots"]:
            if shot["take"] != key:
                continue
            src = shot.get("edit_src",shot["src"])
            lo = max(src[0], issue["src"][0])
            hi = min(src[1], issue["src"][1])
            if hi <= lo:
                continue
            for d in shot.get("inserts", []):
                a,b = [src[0]+frame/f["fps"] for frame in d["frames"]]
                if a <= lo+1e-6 and b > lo:
                    lo = b
            if lo < hi-1e-6:
                unresolved.append(dict(shot=shot["id"], src=[lo,hi], kind=issue["kind"]))
    return unresolved


def check_inserts(shot, frames):
    spans = shot.get("inserts", [])
    need(isinstance(spans,list) and len(spans)<=16, "use up to 16 inserts per shot")
    need(not spans or "punch" not in shot, "choose full-shot punch or inserts")
    last = 0
    for d in spans:
        need(isinstance(d,dict) and set(d) <= {"frames","zoom","from","via","to"}, "invalid insert")
        a,b = d["frames"]
        need(type(a) is int and type(b) is int and last <= a < b <= frames,
             "insert frame ranges must be ordered, non-overlapping and inside the shot")
        need(1 < number(d["zoom"]) <= 2, "insert zoom must be above 1 and at most 2")
        for name in ("from","via","to"):
            if name in d or name == "from":
                x,y = d[name]
                need(number(x) <= 1 and number(y) <= 1, "use 0..1 for crop position")
        last = b


def insert_filters(filters, source, shot, index, w, h, method, fps):
    """Cut to moving detail and back, using each original frame exactly once."""
    spans = []
    last = 0
    for d in shot["inserts"]:
        a,b = d["frames"]
        if last < a:
            spans.append((last,a,None))
        spans.append((a,b,d))
        last = b
    if last < shot["frames"]:
        spans.append((last,shot["frames"],None))
    tag = f"part{index}_"
    ins = [f"[{tag}in{j}]" for j in range(len(spans))]
    outs = [f"[{tag}out{j}]" for j in range(len(spans))]
    filters.append(source+f"split={len(spans)}"+"".join(ins))
    for j,(a,b,d) in enumerate(spans):
        crop = ""
        if d:
            def axis(k):
                x = d["from"][k]
                y = d.get("to",d["from"])[k]
                mid = d.get("via",[(x+y)/2]*2)[k]
                u = f"n/{max(b-a-1,1)}"
                return f"({x}+({mid-x})*min(1,2*{u})+({y-mid})*max(0,2*{u}-1))"
            z=d["zoom"]
            crop=(f"crop=trunc(iw/{z}/2)*2:trunc(ih/{z}/2)*2:"
                  f"x='(iw-ow)*{axis(0)}':y='(ih-oh)*{axis(1)}',")
        filters.append(ins[j]+f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,"+
                       crop+f"scale={w}:{h}:flags={method},setsar=1,format=yuv420p"+outs[j])
    filters.append("".join(outs)+f"concat=n={len(spans)}:v=1:a=0,settb=1/{fps},setpts=N[v{index}]")
