"""Align approved short effects to reviewed, normal-speed source events."""
import math
from pathlib import Path

from project import digest, fingerprint, ident, load, local, need, number


def resolve(root, f, timeline, ledger, spec, checked):
    need(isinstance(spec, dict) and set(spec) <= {"shot","event","offset"}, "expected shot, event and optional offset")
    sid = ident(spec["shot"])
    event = ident(spec["event"])
    delta = spec.get("offset", 0)
    need(type(delta) in (int, float) and math.isfinite(delta), "invalid effect offset")
    shot = next((s for s in timeline if s["id"] == sid), None)
    need(shot is not None, "unknown effect shot "+sid)
    key = shot["take"]
    media = ledger["media"].get(key,{})
    seen = media.get("observed",{})
    need(seen.get("decision") in ("adapt","keep") and seen.get("sha256")==media.get("sha256")
         and media.get("plan")==fingerprint(f,key), "watch current take before effects: "+key)
    if key not in checked:
        for m in (media,media.get("picture")):
            if m:
                need(digest(local(root,m["path"]))==m["sha256"], "take changed "+key)
        checked.add(key)
    need(event in seen.get("events",{}), "mark "+event+" on "+key+" with flow-watch --event")
    t = number(seen["events"][event])
    need(shot["src"][0] <= t < shot["src"][1], "effect event outside trim "+sid)
    at = round(shot["start"] + t - shot["src"][0] + delta, 6)
    need(0 <= at < timeline[-1]["end"], "effect outside film "+sid)
    return dict(shot=sid, take=key, event=event, source=t, offset=delta, at=at,
                picture=media.get("picture",media)["sha256"])


def mapped(root, f, timeline, ledger, manifest):
    manifest = Path(manifest).resolve()
    rows = load(manifest)
    need(isinstance(rows,list) and rows,"effects expects a non-empty list of local files and their sync points")
    checked = set()
    for row in rows:
        need(isinstance(row,dict) and set(row) <= {"file","shot","event","offset","db"}, "unknown effect setting")
        path = local(manifest.parent,row["file"])
        need(path.is_file(),"missing effect file")
        db = row.get("db",0)
        need(type(db) in (int,float) and -80 <= db <= 12, "invalid effect gain")
        spec = {k:row[k] for k in ("shot","event","offset") if k in row}
        yield path, db, resolve(root,f,timeline,ledger,spec,checked)


def check(root, f, timeline, ledger, tracks):
    checked = set()
    for track in tracks:
        if track["avd_conform"] != "effects":
            continue
        old = track["effect"]
        spec = {k:old[k] for k in ("shot","event","offset")}
        now = resolve(root,f,timeline,ledger,spec,checked)
        need(now==old and now["at"]==track["at"] and track["role"]=="foley",
             "action or edit changed, rerun conform --effects")
