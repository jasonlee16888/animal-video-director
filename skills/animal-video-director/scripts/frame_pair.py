"""Validate optional reference pairs and bind an operator's visual review to exact files."""
import json
import re

import project as p


def ambience(take):
    """An opt-in prompt direction, distinct from approving any audio for the final edit."""
    if "native_ambience" not in take:
        return None
    value = take["native_ambience"]
    p.need(isinstance(value, str) and value.strip() and len(value.splitlines()) == 1,
           "native_ambience needs one line describing on-location sounds")
    return value.strip()


def image(root, relative, ratio):
    path = p.local(root, relative)
    codecs = {".jpg":"mjpeg", ".jpeg":"mjpeg", ".png":"png", ".webp":"webp"}
    ext = path.suffix.lower()
    p.need(path.is_file() and ext in codecs and 0 < path.stat().st_size <= 8*1024**2,
           "pair requires two local JPEG, PNG or WebP files up to 8 MiB each")
    # Restrict the demuxer to the expected still format. Do not follow playlist references.
    fmt = {".png":"png_pipe", ".webp":"webp_pipe"}.get(ext, "jpeg_pipe")
    args = ["-protocol_whitelist","file,pipe","-f",fmt,"-i",path]
    data = json.loads(p.run(["ffprobe","-v","error",*args,"-show_entries",
                             "stream=codec_name,width,height","-of","json"]).stdout)
    stream, = data["streams"]
    width, height = p.FORMATS[ratio]
    w, h = stream["width"], stream["height"]
    p.need(stream["codec_name"] == codecs[ext] and w > 0 and h > 0 and
           abs((w/h)/(width/height)-1) < .018, f"{path.name}: recompose for {ratio}")
    p.run(["ffmpeg","-v","error","-xerror",*args,"-map","0:v:0","-frames:v","1","-f","null","-"])
    return path.name, p.digest(path)


def inspect(root, f, key):
    """Return the dual-slot portion of the Flow spec. Leave old single-frame specs alone."""
    t = f["takes"][key]
    if "last_frame" not in t:
        return {}
    p.need(t.get("first_frame") and t["last_frame"], key+": last_frame requires first_frame")
    first, start = image(root, t["first_frame"], f["ratio"])
    last, end = image(root, t["last_frame"], f["ratio"])
    p.need(first.casefold() != last.casefold(), key+": use distinct filenames for Start and End")
    p.need(start != end, key+": the two reference frames are identical")
    return dict(first=first, image_sha256=start, last=last, last_image_sha256=end)


def notes(data):
    fields = []
    for name in ("support", "camera", "scale"):
        value = data.get(name)
        p.need(isinstance(value, str) and len(re.sub(r"[\W_]", "", value)) >= 4,
               "describe what is visible across both images for --"+name)
        fields.append(value.strip())
    p.need(len(set(fields)) == len(fields), "describe support, camera and scale separately")


def check(root, f, key, record=None):
    """A pair review follows the A2 first-frame check. Filenames alone are insufficient."""
    p.need(p.ident(key) in f["takes"] and "last_frame" in f["takes"][key],
           "flow-pair requires a take with first_frame and last_frame")
    pair = inspect(root,f,key)
    base = dict(take=key, plan=p.fingerprint(f,key), ratio=f["ratio"], **pair)
    path = p.local(root, "frame-checks/"+key+".pair.json")
    p.need(path == root/"frame-checks"/(key+".pair.json"), "unexpected review path")
    if record is not None:
        data = dict(**base, decision=record.decision, support=record.support.strip(),
                    camera=record.camera.strip(), scale=record.scale.strip(), time=p.now())
        notes(data)
        p.dump(path, data)
        return data
    data = p.load(path) if path.is_file() else {}
    p.need(data.get("decision") == "match" and all(data.get(k) == v for k,v in base.items()),
           f"review the current Start and End images: flow-pair PROJECT {key} --support ... --camera ... --scale ...")
    notes(data)
    return data
