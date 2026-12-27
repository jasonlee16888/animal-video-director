"""Find useful frames for visual inspection and bind the resulting notes to the footage."""
import tempfile
import realism
import photography
import re
from pathlib import Path

from project import digest, dump, ident, load, local, need, now, number, run

FIELDS = ("anatomy", "contact", "motion", "cast", "style")


class StaleReview(ValueError):
    """The visual comparison changed after a new import or picture edit."""


def add_commands(sub):
    p = sub("dailies", "scan one take, inspect consecutive frames or record a visual review")
    p.add_argument("take")
    p.add_argument("--at", type=float, help="center the contact strip on this source second")
    p.add_argument("--picture", action="store_true", help="check the registered picture replacement")
    p.add_argument("--against", help="compare a different take instead of the previous one")
    p.add_argument("--review", type=Path, help="completed copy of the generated review template")


def _motion(path, duration):
    filters = ("setpts=PTS-STARTPTS,scale=144:-2:flags=area,format=yuv420p,"
               "freezedetect=n=-45dB:d=0.55,scdet=t=8,metadata=mode=print:file=-")
    log = run(["ffmpeg", "-v", "error", "-xerror", "-threads", "2", "-filter_threads", "1",
               "-protocol_whitelist", "file,pipe", "-i", path, "-map", "0:v:0", "-an",
               "-vf", filters, "-f", "null", "-"]).stdout
    times, alerts = [], []
    freeze = None
    peak = (0., 0)
    for line in log.splitlines():
        key, _, value = line.partition("=")
        if line.startswith("frame:"):
            times.append(number(float(line.split("pts_time:")[1]), "source timestamp"))
        elif key == "lavfi.scd.mafd" and float(value) > peak[0]:
            peak = float(value), len(times) - 1
        elif key == "lavfi.scd.score" and float(value) >= 8:
            t = times[-1]
            alerts.append(dict(kind="jump", src=[max(0, round(t-.15, 6)), min(duration, round(t+.15, 6))],
                               at=t, score=float(value)))
        elif key == "lavfi.freezedetect.freeze_start":
            freeze = float(value)
        elif key == "lavfi.freezedetect.freeze_end" and freeze is not None:
            alerts.append(dict(kind="hold", src=[freeze, min(duration, float(value))]))
            freeze = None
    need(times, "no video timestamps available for visual review")
    if freeze is not None:
        alerts.append(dict(kind="hold", src=[freeze, duration]))
    return times, peak[1], alerts


def _tile(inputs, out, cols, width):
    """One source per row group. Frame indices are decoded ordinals, independent of nominal fps."""
    args = ["ffmpeg", "-v", "error", "-xerror", "-filter_complex_threads", "2"]
    filters = []
    for i, (path, frames) in enumerate(inputs):
        args.extend(["-threads", "2", "-protocol_whitelist", "file,pipe", "-i", path])
        expr = "+".join(f"eq(n\\,{j})" for j in frames)
        rows = (len(frames)+cols-1)//cols
        filters.append(f"[{i}:v:0]select={expr},scale={width}:-2,setsar=1,"
                       f"tile={cols}x{rows}:margin=3:padding=3:color=0x10202a[r{i}]")
    if len(inputs) == 2:
        filters.append("[r0][r1]vstack=inputs=2[out]")
    dest = "[out]" if len(inputs) == 2 else "[r0]"
    run(args+["-filter_complex", ";".join(filters), "-map", dest, "-q:v", "2", "-frames:v", "1", out])
    need(out.is_file() and out.stat().st_size, "could not extract review sheet")


def _sample(n, count):
    count = min(n, count)
    return [round(j*(n-1)/max(count-1, 1)) for j in range(count)]


def _asset(root, m):
    path = local(root, m["path"])
    need(path.is_file() and digest(path) == m["sha256"], "changed dailies footage, verify the import")
    return path


def _context(root, f, ledger, key, picture, against):
    media = ledger["media"]
    need(ident(key) in media and key in f["takes"], "ingest the take before checking it")
    m = media[key]
    if picture:
        need("picture" in m, "no replacement picture is registered")
        m = m["picture"]
    if against is None:
        order = list(dict.fromkeys(s["take"] for s in f["shots"]))
        if key in order:
            against = next((k for k in reversed(order[:order.index(key)]) if k in media), None)
    prior = None
    if against is not None:
        need(ident(against) in media and against != key, "compare another imported take")
        prior = media[against]
        prior = prior.get("picture", prior)
    ref = dict(take=against, sha256=prior["sha256"]) if prior else None
    need(re.fullmatch(r"[0-9a-f]{64}", m["sha256"]), "invalid footage hash")
    identity = dict(take=key, sha256=m["sha256"], picture=picture, against=ref)
    variant = "picture" if picture else "raw"
    rel = f'dailies/{key}/{variant}-{m["sha256"][:16]}'
    d = local(root, rel)
    need(d == root/rel, "unexpected dailies location")
    return identity, m, prior, d


def _fields(f):
    if not realism.active(f):
        return FIELDS
    return FIELDS + realism.EXTRA + (("setting", "reaction") if photography.profile(f) else ())


def _validate(data, identity, duration, fields=FIELDS):
    need(isinstance(data, dict) and type(data.get("picture")) is bool and
         all(k in data and data[k] == v for k, v in identity.items()),
         "stale review, recheck the footage and comparison take")
    decision = data["decision"]
    need(decision in ("keep", "adapt", "revise"), "choose keep, adapt or revise")
    notes = data["notes"]
    need(isinstance(notes, dict) and all(isinstance(notes.get(k), str) and notes[k].strip() for k in fields),
         "record visual evidence for " + ", ".join(fields))
    issues = data["issues"]
    need(isinstance(issues, list), "issues must be a list")
    need((decision != "revise" or issues) and (decision != "keep" or not issues),
         "use adapt or revise with issue ranges, keep only with no issues")
    clean = []
    for issue in issues:
        need(issue["kind"] in fields and isinstance(issue["note"], str) and issue["note"].strip(),
             "supply an issue kind and observation")
        need(isinstance(issue["src"], list), "issue src must contain source seconds")
        start, end = map(number, issue["src"])
        need(start < end <= duration, "issue outside source range")
        clean.append(dict(kind=issue["kind"], src=[start, end], note=issue["note"]))
    return dict(identity, decision=decision, notes={k: notes[k] for k in fields}, issues=clean)


def check(root, f, ledger, k, picture=False):
    identity, media, prior, d = _context(root, f, ledger, k, picture, None)
    path = d/"review.json"
    need(not path.is_symlink(), "unexpected review location")
    if not path.is_file():
        return None
    _asset(root, media)
    if prior:
        _asset(root, prior)
    evidence = load(path)
    if identity["against"] != evidence.get("against"):
        raise StaleReview("previous take changed, rescan "+k+(" --picture" if picture else ""))
    return _validate(evidence, identity, ledger["media"][k]["seconds"], _fields(f))


def scan(root, f, ledger, k, at=None, picture=False, against=None):
    identity, media, prior, d = _context(root, f, ledger, k, picture, against)
    path = _asset(root, media)
    duration = ledger["media"][k]["seconds"]
    if at is not None:
        need(number(at) < duration, "contact outside source range")
    previous = _asset(root, prior) if prior else None
    d.mkdir(exist_ok=True, parents=True)
    times, peak, alerts = _motion(path, duration)
    center = peak if at is None else min(range(len(times)), key=lambda j: abs(times[j]-at))
    first = max(0, min(center-4, len(times)-9))
    window = list(range(first, min(first+9, len(times))))
    overview = _sample(len(times), 12)
    result = dict(identity, source=str(path), seconds=duration, alerts=alerts,
                  peak_motion=times[peak], center=times[center],
                  overview_times=[times[j] for j in overview], contact_times=[times[j] for j in window])
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        tmp = Path(tmp)
        contact = f"contact-{center:06}.jpg"
        _tile([(path, overview)], tmp/"overview.jpg", 4, 220)
        _tile([(path, window)], tmp/contact, 3, 320)
        names = {"overview": "overview.jpg", "contact": contact}
        if previous:
            key = identity["against"]["take"]
            pts, _, _ = _motion(previous, ledger["media"][key]["seconds"])
            top, bottom = _sample(len(pts), 4), _sample(len(times), 4)
            _tile([(previous, top), (path, bottom)], tmp/"continuity.jpg", 4, 260)
            names["continuity"] = "continuity.jpg"
            result["continuity_times"] = [[pts[j] for j in top], [times[j] for j in bottom]]
        template = dict(identity, decision="", notes={k: "" for k in _fields(f)}, issues=[])
        dump(tmp/"template.json", template)
        names["template"] = "template.json"
        for key, name in names.items():
            (tmp/name).replace(d/name)
            result[key] = str(d/name)
    result["action"] = "inspect motion, character and contact in the video before recording a verdict"
    if realism.active(f):
        result["intent"] = realism.directions(f, k)
        profile = photography.profile(f)
        if profile:
            result["photography"] = profile["name"]
            result["review_focus"] = profile["review"]
    dump(d/"scan.json", result)
    return result


def process(root, f, a):
    ledger = load(root/"ledger.json")
    if not a.review:
        return scan(root, f, ledger, a.take, a.at, a.picture, a.against)
    need(a.against is None and a.at is None, "review against the default comparison without --at")
    identity, media, prior, d = _context(root, f, ledger, a.take, a.picture, None)
    _asset(root, media)
    if prior:
        _asset(root, prior)
    data = _validate(load(a.review), identity, ledger["media"][a.take]["seconds"], _fields(f))
    data["time"] = now()
    dump(d/"review.json", data)
    return data
