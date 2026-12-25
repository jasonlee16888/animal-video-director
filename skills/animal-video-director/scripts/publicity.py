"""Make a local poster and editable release copy from an existing, uncaptioned export."""
import math
import re
import shutil
import tempfile
import unicodedata
from fractions import Fraction
from pathlib import Path

import captions
from project import digest, dump, ident, load, local, need, number, probe, run, write


def add_commands(sub):
    p = sub("publicity", "draft a poster and post locally from a finished master")
    p.add_argument("version")
    p.add_argument("--edition", default="post1", help="new name for a revision")
    p.add_argument("--until", type=float, help="exclude this second and everything after it")
    p.add_argument("--at", type=float, help="pick a reviewed frame before the cutoff")
    p.add_argument("--plain", action="store_true", help="omit title lettering")
    p.add_argument("--font", default=captions.FONT)


def text(s):
    need(isinstance(s, str) and s.strip() and "\x00" not in s, "supply non-empty publicity text")
    return s.strip()


def units(s):
    return sum(1 if unicodedata.east_asian_width(c) in "WF" else .59 for c in s)


def split_title(title):
    # Prefer a natural break. Drop the comma only on the poster.
    if re.search(r"[{}\\]",title):
        return ""
    if units(title) <= 8:
        return title
    parts = [v.strip() for v in re.split("[，,。！？!?、·]| +", title)]
    if len(parts) == 2 and all(parts) and max(map(units, parts)) <= 12:
        return "\n".join(parts)
    return title if units(title) <= 12 else ""


def draft(f, data, end, seconds):
    title = text(data.get("title", f["title"]))
    need(len(title.splitlines()) == 1, "title must fit on one line")
    zh = bool(re.search(r'[\u3400-\u9fff]', title))
    if "post" in data:
        post = text(data["post"])
    else:
        # Use only opening dialogue, never later beats or the full production brief.
        cues = [c["text"] for c in f.get("captions", []) if c["end"] <= end][:2]
        opener = ("".join(q.strip()+"。" if q[-1] not in "！？。…" else q for q in cues)
                  if zh else " ".join(cues))
        lead = ("“"+opener+"”") if opener else re.split(
            r"[。！？!?\n]|\.\s", f.get("brief", ""), 1)[0].strip()
        if not lead or lead == title or len(lead) > 96 or re.search(r"[/\\@]|https?:|[{}]",lead):
            lead = title
        runtime = f"{seconds:g} 秒动画短片" if zh else f"{seconds:g}s animated short"
        post = lead if lead != title else runtime
    tags = data.get("tags", ["动物短剧"] if zh else ["AnimalAnimation"])
    need(isinstance(tags, list) and all(isinstance(t,str) and re.fullmatch(r"\w+", t)
                                         for t in tags), "use individual tags without # or spaces")
    headline = data.get("headline", split_title(title))
    need(isinstance(headline,str), "headline must be a string")
    if headline:
        captions.clean([dict(start=0,end=1,text=headline)], 1)
        need(all(0 < units(x) <= 12 for x in headline.split("\n")), "use a shorter poster headline")
    position = data.get("position", "bottom")
    need(position in ("bottom","top"), "choose top or bottom")
    return dict(title=title, headline=headline, post=post, tags=tags, until=end, position=position)


def choose(src, fps, until, at):
    # Work in frame indices so neither seeking nor rounding crosses the story boundary.
    last = math.ceil(until * fps - 1e-8) - 1
    need(last >= 0, "empty cover window")
    if at is not None:
        need(number(at) < until, "cover must precede the spoiler cutoff")
        return min(last, math.floor(at * fps)), []
    step = max(1, (last+1)//16)
    start = step//2
    select = f"select='between(n,{start},{last})*not(mod(n-{start},{step}))'"
    blur = ",blurdetect" if " blurdetect " in run(["ffmpeg","-hide_banner","-filters"]).stdout else ""
    filters = select + ",scale=320:-2,signalstats" + blur + ",metadata=print:file=-"
    raw = run(["ffmpeg","-v","error","-protocol_whitelist","file,pipe","-i",src,
               "-an","-vf",filters,"-frames:v",str((last-start)//step+1),"-f","null","-"]).stdout
    scores = []
    for i, block in enumerate(re.split(r"(?m)^frame:",raw)[1:]):
        n = start+i*step
        fields = dict(re.findall(r"lavfi\.(?:signalstats\.)?(\w+)=(\S+)",block))
        y = float(fields["YAVG"])
        contrast = float(fields["YHIGH"]) - float(fields["YLOW"])
        if n > last or y < 20 or y > 232 or contrast < 4:
            continue
        b = float(fields.get("blur", 0))
        # Favour crisp, well-exposed reactions. Avoid excessive change and fades.
        score = (min(contrast,160) - .25 * abs(y-120) - (8*b if math.isfinite(b) else 40)
                 - .4 * max(0, float(fields["YDIF"])-16))
        scores.append(dict(frame=n, score=round(score,2)))
    need(scores, "no clear opening frame, choose a reviewed --at before --until")
    scores.sort(key=lambda item: item["score"], reverse=True)
    return scores[0]["frame"], scores


def lettering(copy, style, w, h, font):
    lines = copy["headline"].splitlines()
    # Reuse the same type family and accent as the episode, with a larger final line.
    header = captions.ass([],style,w,h,font)
    amber = captions.COLORS[style][1]
    accent = "&H"+amber[4:]+amber[2:4]+amber[:2]+"&"
    portrait = h > w
    base = min(w*.157 if portrait else h*.131, w*.80/max(map(units, lines)))
    y = h*(.80 if copy["position"]=="bottom" else .19)
    for j, line in enumerate(lines):
        hero = j == len(lines)-1
        size = round(base * (1 if hero else .74))
        color = accent if hero and j else "&HF8FCFF&"
        pos = round(y + (j-(len(lines)-1)*.5)*base*.86)
        tag = (r"{\an5\pos(%d,%d)\fs%d\bord%.1f\shad%.1f\c%s}" %
               (w//2, pos, size, max(1,size*.05), size*.045, color))
        header += f"Dialogue: 0,0:00:00.00,0:00:01.00,Story,,0,0,0,,{tag}{line}\n"
    return header


def build(root, f, a):
    version = ident(a.version)
    edition = ident(getattr(a,"edition","post1"))
    target = local(root, f"publicity/{version}/{edition}")
    need(not target.exists(), "choose a fresh --edition")
    srcdir = local(root, "exports/"+version)
    report = load(local(srcdir,"review.json"))
    need(report["file"] == "clean.mp4" and report.get("kind","master") == "master"
         and report["decoded"], "use a decoded clean master, not a preview")
    src = local(srcdir,"clean.mp4")
    need(digest(src)==report["sha256"], "master changed since export")
    snapshot = local(srcdir,"film.json")
    if snapshot.exists():
        f = load(snapshot)
    path = local(root, "publicity.json")
    data = load(path) if path.exists() else {}
    need(isinstance(data,dict) and not set(data)-{"title","headline","post","tags","until","position"},
         "unexpected publicity.json fields")
    stream, seconds = probe(src,"video")
    fps = report["fps"]
    need(number(fps)>0 and stream["avg_frame_rate"] != "0/0" and
         abs(float(Fraction(stream["avg_frame_rate"])) - fps)<.01, "master frame rate mismatch")
    end = getattr(a,"until",None)
    if end is None:
        end = data.get("until", min(seconds*.4, 8))
    need(0 < number(end) <= seconds, "spoiler cutoff outside master")
    srt = local(srcdir,"captions.srt")
    if srt.is_file() and "post" not in data:
        f = dict(f, captions=captions.read_srt(srt))
    copy = draft(f,data,end,seconds)
    frame, scores = choose(src,fps,end,getattr(a,"at",None))
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as name:
        d = Path(name)
        cmd = ["ffmpeg","-hide_banner","-loglevel","warning","-xerror","-protocol_whitelist","file,pipe",
               "-i",src,"-an","-vf"]
        pick = f"select=eq(n\\,{frame}),setpts=PTS-STARTPTS"
        def photo(filters, out):
            r = run(cmd+[filters,"-frames:v","1","-map_metadata","-1","-q:v","2","-update","1",out],cwd=d)
            need((d/out).is_file(), "cover frame unavailable")
            need("failed to find any fallback" not in r.stderr.lower(), "missing poster glyphs, use --font or --plain")
        photo(pick, "frame.jpg")
        if not getattr(a,"plain",False) and copy["headline"]:
            write(d/"title.ass", lettering(copy, f["style"], stream["width"], stream["height"], getattr(a,"font",captions.FONT)))
            photo(pick+",ass=title.ass", "cover.jpg")
        else:
            shutil.copyfile(d/"frame.jpg",d/"cover.jpg")
        tags = " ".join("#"+t for t in copy["tags"])
        write(d/"post.txt", "\n\n".join([copy["title"],copy["post"],tags]).rstrip()+"\n")
        write(d/"short.txt", copy["title"]+"\n"+copy["post"].splitlines()[0]+"\n")
        dump(d/"copy.json",copy)
        dump(d/"report.json",dict(master=report["sha256"], frame=frame, seconds=frame/fps,
                                  candidates=scores, review="unchecked"))
        d.rename(target)
    return dict(cover=str(target/"cover.jpg"), post=str(target/"post.txt"), copy=str(target/"copy.json"),
                short=str(target/"short.txt"),
                at=frame/fps, review="Check the draft for spoilers, readable type and visible action. Local files only.")
