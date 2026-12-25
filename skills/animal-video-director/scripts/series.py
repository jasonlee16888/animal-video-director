"""Carry approved visual identity across episodes without reusing a shot or its budget."""
from pathlib import Path
import re
import shutil
import tempfile
import project as p


def add_commands(sub):
    q = sub("cast-lock", "save one role for sequels, keeping completed shots unchanged")
    q.add_argument("actor")
    q.add_argument("--anchors", required=True, help="visible features that must survive every cut")
    q.add_argument("--look", help="identity without the current staging, defaults to the cast entry")
    q.add_argument("--image", help="cleared project-relative still, PNG, JPEG or WebP")
    q.add_argument("--delivery", default="", help="acting notes only, never a private voice ID")
    q.add_argument("--activate", action="store_true", help="also lock this episode before shooting")
    q.add_argument("--replace", action="store_true", help="replace the whole card for this actor")


def _words(value):
    p.need(isinstance(value, str) and value.strip() and len(value) <= 1200 and
           not re.search(r"[:][/\\]|(?:^|\s)(?:[.~]*/|@)|[\r\n\\]|"
                         r"(?:voice|speaker|file|libfile)[_-](?:id|[\w-]{12,})|"
                         r"\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b", value, re.I),
           "use a short public description without paths, links or private IDs")
    return value


def _image(root, item):
    if "image" not in item:
        p.need("sha256" not in item, "missing cast image")
        return None
    name = item["image"]
    p.need(re.fullmatch(r"cast/refs/[a-f0-9]{64}\.(png|jpg)", name)
           and Path(name).stem == item["sha256"], "invalid cast reference")
    src = p.local(root, name)
    p.need(src == root/name and src.is_file() and p.digest(src) == item["sha256"],
           "missing or changed cast reference, restore the approved still")
    return src


def _copy(root, src):
    sha = p.digest(src)
    name = f"cast/refs/{sha}{src.suffix}"
    dest = p.local(root, name)
    p.need(dest == root/name, "unexpected cast reference location")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        with tempfile.TemporaryDirectory(dir=dest.parent) as folder:
            temp = Path(folder)/"copy"
            shutil.copyfile(src, temp)
            p.need(p.digest(temp) == sha, "reference changed during copy")
            temp.replace(dest)
    item = dict(image=name, sha256=sha)
    _image(root, item)
    return item


def _still(root, name):
    src = p.local(root, name)
    codec = {".png":"png", ".jpg":"mjpeg", ".jpeg":"mjpeg", ".webp":"webp"}.get(src.suffix.lower())
    p.need(codec and src.is_file(), "expected a local PNG, JPEG or WebP still")
    # Force the image decoder and drop embedded metadata and the original filename.
    with tempfile.TemporaryDirectory(dir=root) as folder:
        clean = Path(folder)/"still.png"
        p.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file",
               "-f", "image2pipe", "-c:v", codec, "-max_pixels", 64000000, "-i", src,
               "-map_metadata", "-1", "-frames:v", 1, "-pix_fmt", "rgba", "-c:v", "png",
               "-f", "image2", clean])
        return _copy(root, clean)


def _card(actor, item):
    p.ident(actor)
    p.need(set(item) <= {"look","anchors","delivery","image","sha256"},
           "unexpected field in cast card")
    _words(item["look"])
    _words(item["anchors"])
    if "delivery" in item:
        _words(item["delivery"])


def _verify(root, f):
    for actor, item in f.get("cast_lock", {}).items():
        _card(actor, item)
        p.need(f["cast"].get(actor) == item["look"], "cast drift for "+actor)
        _image(root, item)


def check(root, f):
    frozen = p.local(root, "cast/active.json")
    if frozen.exists():
        p.need(p.load(frozen) == f.get("cast_lock"), "cast lock changed, restore cast/active.json in film.json")
    _verify(root, f)


def _activate(root, f):
    _verify(root, f)
    p.dump(p.local(root, "cast/active.json"), f["cast_lock"])


def lines(f, key):
    rows = []
    for actor in f["takes"][key]["cast"]:
        look = f["cast"][actor]
        item = f.get("cast_lock", {}).get(actor)
        if item is not None:
            _card(actor, item)
            p.need(look == item["look"], "cast drift for "+actor)
            look += " Keep unchanged: " + item["anchors"]
        rows.append(actor+" / "+look)
    return "\n".join(rows)


def direction(f, cue):
    voice = f.get("cast_lock", {}).get(cue.get("speaker","lead"), {}).get("delivery")
    return " · ".join(x for x in (voice, cue.get("direction")) if x)


def cast_lock(root, f, a):
    actor = p.ident(a.actor)
    p.need(actor in f["cast"], "unknown cast member")
    path = p.local(root, "cast/series.json")
    cards = p.load(path) if path.exists() else {}
    p.need(a.replace or (actor not in cards and actor not in f.get("cast_lock", {})),
           "existing cast card, use --replace for an intentional redesign")
    if a.activate:
        ledger = p.load(root/"ledger.json")
        p.need(not ledger["jobs"] and not ledger["media"], "activate only before shooting")
        check(root, f)
    item = dict(look=a.look if a.look is not None else f["cast"][actor], anchors=a.anchors)
    if a.delivery:
        item["delivery"] = a.delivery
    _card(actor,item)
    if a.image:
        item.update(_still(root, a.image))
    cards[actor] = item
    if a.activate:
        f["cast"][actor] = item["look"]
        f.setdefault("cast_lock", {})[actor] = item
        _activate(root, f)
        p.dump(root/"film.json", f)
    p.dump(path, cards)
    return dict(actor=actor, active=a.activate, card=item)


def inherit(root, sheet, prior):
    """Only allowlisted text and selected reference stills cross the episode boundary."""
    old = p.load(p.local(prior, "film.json"))
    check(prior, old)
    cards = dict(old.get("cast_lock", {}))
    future = p.local(prior, "cast/series.json")
    if future.exists():
        cards.update(p.load(future))
    p.need(old["style"] in p.STYLES and old["ratio"] in p.FORMATS, "invalid prior style or ratio")
    sheet.update(style=old["style"], ratio=old["ratio"], world=old["world"], cast=dict(old["cast"]))
    for actor, item in cards.items():
        _card(actor, item)
        p.need(actor in sheet["cast"], "unknown series role")
        sheet["cast"][actor] = item["look"]
        _image(prior, item)
    for actor, look in sheet["cast"].items():
        p.ident(actor)
        _words(look)
    if sheet["world"]:
        _words(sheet["world"])
    if cards:
        sheet["cast_lock"] = cards
        for item in cards.values():
            if "image" in item:
                _copy(root, prior/item["image"])
        _activate(root, sheet)


def preset(root, sheet):
    sample = p.load(p.ROOT/"references/overtime.json")
    sheet.update({k:sample[k] for k in ("cast","world","style","ratio")})
    card = dict(look=sheet["cast"]["R"],
                anchors="golden fur, cream cheek pouches, round green glasses, mint knit cardigan, burgundy bow",
                delivery="普通话内心独白，平时语速轻快，慌张时越说越快，面对老板突然放轻声音")
    card.update(_copy(root, p.ROOT/"examples/a1/hamster.jpg"))
    sheet["cast_lock"] = {"R":card}
    _activate(root, sheet)
