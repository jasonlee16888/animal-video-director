"""Fit approved local recordings and optional on-set audio to the picture edit."""
from copy import deepcopy
from pathlib import Path
import shutil
import tempfile
import speech

from project import digest, dump, fingerprint, load, local, need, plan, probe, validate


def native_tracks(timeline, ledger, gain):
    for shot in timeline:
        take = shot["take"]
        need(take in ledger["media"], "ingest every selected take before --native-db: "+take)
        media = ledger["media"][take]
        yield {"avd_conform": "native", "role": "room", "shot": shot["id"],
               "file": media["path"], "sha256": media["sha256"], "in": shot["src"][0],
               "at": shot["start"], "seconds": shot["end"]-shot["start"], "db": gain}


def check_conform(root, f, timeline, ledger, skip_voice=False):
    """Check the full edit, including when only a range will be rendered."""
    skip_voice = skip_voice or speech.wants_beds(f)
    managed = [t for t in f["tracks"] if t.get("avd_conform") and not (skip_voice and t["role"]=="voice")]
    if not managed:
        return
    native = [t for t in managed if t["avd_conform"] == "native"]
    if native:
        need(native == list(native_tracks(timeline, ledger, native[0]["db"])),
             "native audio is stale after a recut or take change, rerun conform --native-db")
    spoken = [t for t in managed if t.get("cue") is not None]
    if spoken:
        cues = speech.spoken(f)
        need(len(spoken) == len(cues), "dialogue changed, rerun conform --speech")
        for t, cue in zip(spoken, cues):
            need(t["cue"] == [cue.get("speaker", "lead"), cue["text"]]
                 and t["at"] == cue["start"] and abs(t["at"]+t["seconds"]-cue["end"]) < .001,
                 "cue changed, check recordings and rerun conform --speech")
    voices = sorted((t for t in f["tracks"] if not skip_voice and t["role"] == "voice"), key=lambda t:t["at"])
    for prev, curr in zip(voices, voices[1:]):
        if prev.get("avd_conform") or curr.get("avd_conform"):
            need(prev["at"]+prev["seconds"] <= curr["at"]+.000001,
                 "overlapping voice tracks, check existing dialogue or use a single aligned stem")
    checked = set()
    for t in managed:
        if t["avd_conform"] != "native" and t["file"] not in checked:
            need(digest(local(root,t["file"])) == t["sha256"], "recording changed, rerun conform")
            checked.add(t["file"])


def conform(root, f, args):
    timeline = validate(f)
    need(f["sound"] == "mix", "silent project, do not schedule audio")
    need(not (args.speech and args.voice), "choose numbered speech or one aligned voice stem")
    if args.speech or args.voice:
        need(not speech.wants_beds(f),
             "wordless project, change speech direction before adding a voice")
    inputs = {"voice": args.speech or args.voice, "room": args.room,
              "foley": args.foley, "score": args.score, "native": args.native_db}
    selected = {key for key,value in inputs.items() if value is not None}
    need(selected, "supply recordings or --native-db")
    ledger = load(root/"ledger.json")
    from performance import check_sync
    check_sync(root,f,ledger)
    total = timeline[-1]["end"]
    updated = deepcopy(f)
    tracks = [t for t in updated["tracks"] if t.get("avd_conform") not in selected]
    updated["tracks"] = tracks
    preserved = len(tracks)
    warnings = []
    copies = {}

    def recording(path, role, db=0, at=0, cue=None, limit=None):
        src = Path(path).resolve()
        ext = src.suffix.lower()
        need(ext in (".wav", ".m4a", ".aac", ".mp3", ".flac", ".ogg", ".opus", ".aif", ".aiff"),
             "use a local audio file such as WAV")
        _, duration = probe(src, "audio")
        if cue is not None:
            need(at+duration <= limit+.000001,
                 f"{src.name} overlaps the next cue or end. Retake the line or move the cut.")
            cue["end"] = min(limit, at+duration)
        elif role == "voice":
            need(abs(duration-total) <= .050001, "supply one aligned voice stem covering the film")
        elif duration < total-.05:
            warnings.append(f"{role} ends at {duration:.3f}s, no looping applied")
        sha = digest(src)
        rel = f"audio/conform/{sha}{ext}"
        copies[rel] = (src, sha)
        track = dict(avd_conform=role, role=role, file=rel, sha256=sha, at=at,
                     seconds=min(duration,total-at), db=db)
        if cue is not None:
            track["cue"] = [cue.get("speaker", "lead"), cue["text"]]
        tracks.append(track)

    if args.speech:
        cues = speech.spoken(updated)
        need(cues, "numbered speech needs caption cues")
        lines = load(local(root, "voice-plan.json"))
        need(len(lines) == len(cues), "stale voice plan, rerun plan and check line order")
        for i, (cue, line) in enumerate(zip(cues, lines)):
            name = f"{i+1:03}.wav"
            need(line["file"] == name and line["speaker"] == cue.get("speaker","lead")
                 and line["text"] == cue["text"] and line["start"] == cue["start"],
                 "stale voice plan, rerun plan and verify "+name)
            # A visual-only subtitle can still bound the preceding cue.
            limit = next((c["start"] for c in updated["captions"] if c["start"]>cue["start"]),total)
            recording(local(Path(args.speech).resolve(), name), "voice", at=cue["start"],
                      cue=cue, limit=limit)
    elif args.voice:
        recording(args.voice, "voice")
    for role in ("score","foley","room"):
        if inputs[role]:
            recording(inputs[role], role, args.score_db if role == "score" else 0)
    if args.native_db is not None:
        lengths = {}
        for shot, track in zip(timeline, native_tracks(timeline, ledger, args.native_db)):
            key = shot["take"]
            if key not in lengths:
                media = ledger["media"][key]
                path = local(root, media["path"])
                need(digest(path) == media["sha256"] and media["plan"] == fingerprint(f,key),
                     "inspect changed source before keeping audio: "+key)
                stream, lengths[key] = probe(path, "audio")
                need(abs(float(stream.get("start_time") or 0)) < .025,
                     "nonzero audio origin, align a separate bed manually")
            need(track["in"]+track["seconds"] <= lengths[key]+.025,
                 "source audio is too short for "+shot["id"])
            tracks.append(track)
    validate(updated)
    for rel, (src, sha) in copies.items():
        dest = local(root, rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                tmpfile = Path(tmp)/"recording"
                shutil.copyfile(src, tmpfile)
                need(digest(tmpfile) == sha, "recording changed while copying")
                tmpfile.replace(dest)
    check_conform(root, updated, timeline, ledger)
    plan(root, updated)
    dump(root/"film.json", updated)
    return dict(seconds=total, scheduled=len(tracks)-preserved, preserved=preserved,
                updated=sorted(selected), warnings=warnings, listening="unchecked")
