#!/usr/bin/env python3
"""Style and time story captions. Re-caption a finished clip without touching its audio."""
import argparse
import re
import sys
import tempfile
import unicodedata
from pathlib import Path
sys.dont_write_bytecode = True
from project import ROOT, LOCAL_STYLES, STYLES, load, need, number, probe, run, write

# Light, emphasis, edge, shadow. The two layout planes keep a prop or a landing clear.
COLORS = {
    "A3": ("FFFAEC", "FFC751", "263950", "102034"),
    "A4": ("FFFDF0", "FFDD72", "462644", "34203C"),
    "B3": ("FFF5C7", "FFB34E", "172435", "101725"),
    "B5": ("FFFBF1", "FF9570", "28211F", "272723"),
    "B6": ("FFFFFF", "FFFFFF", "090909", "000000"),
    "A1": ("FFFBF2", "FFD17F", "17162A", "101329"),
    "A2": ("FFF8F1", "FFA5B8", "172533", "0D1924"),
    "B1": ("FFF8E4", "FFCC82", "4A293A", "291D32"),
    "A5": ("FFF8E9", "FFD574", "36201C", "251413"),
    "A6": ("F0F9FF", "92EEFF", "112943", "071729"),
    "B2": ("FFF6E1", "FFCF70", "4B231E", "401D1C"),
    "B4": ("FFFFFF", "66FDE8", "12143D", "12143D"),
}
FONT = "Noto Sans CJK SC"


def stamp(sec, scale=1000):
    s, frac = divmod(round(sec*scale), scale)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    if scale == 100:
        return f"{h}:{m:02}:{s:02}.{frac:02}"
    return f"{h:02}:{m:02}:{s:02},{frac:03}"


def clean(cues, duration):
    last = 0
    out = []
    for cue in cues:
        a, b = number(cue["start"]), number(cue["end"])
        text = cue["text"].strip()
        need(last <= a < b <= duration+.001, "captions overlap or exceed the film")
        need(round(b*100)>round(a*100), "caption under one centisecond")
        need(text and len(text.splitlines()) <= 2, "use one or two lines per cue")
        need(cue.get("position","bottom") in ("bottom","top"),"use top or bottom")
        need(cue.get("accent","") in text, "accent must be part of the caption")
        need(not re.search(r"[{}\\\r\x00]",text), "use plain text captions without ASS markup")
        need(cue.get("emphasis","none") in ("none","pop","fade"),"unknown emphasis")
        need(.8<=number(cue.get("scale",1))<=1.3, "caption scale must be 0.8..1.3")
        out.append(dict(cue,text=text))
        last = b
    need(out, "no captions in range")
    return out


def srt(cues):
    return "".join(f'{i}\n{stamp(c["start"])} --> {stamp(c["end"])}\n{c["text"]}\n\n'
                   for i, c in enumerate(cues,1)).rstrip("\n")+"\n"


def read_srt(path):
    def seconds(t):
        h,m,s,ms = map(int,re.split("[:,.]",t))
        need(0<=s<60 and 0<=m<60, "invalid timestamp")
        return ((h*3600+m*60+s)*1000+ms)/1000
    blocks = re.split(r'\n[ \t]*\n',path.read_text(encoding="utf-8-sig").strip())
    times = r"(\d{2,}:\d{2}:\d{2}[,.]\d{3})"
    rows = []
    for block in blocks:
        lines = block.splitlines()
        need(len(lines)>=3 and lines[0].isdigit(),"expected numbered SRT cues")
        m = re.fullmatch(times+r"\s*-->\s*"+times,lines[1].strip())
        need(m,"invalid SRT timing")
        rows.append(dict(start=seconds(m[1]),end=seconds(m[2]),text="\n".join(lines[2:])))
    return rows


def example(style, lang="zh"):
    need(style in LOCAL_STYLES, "no demo timeline for this style, use project captions")
    data=load(ROOT/"examples"/style.lower()/"captions.json")
    out=[]
    for row in data:
        cue=dict(start=row["start"],end=row["end"],text=row[lang],
                 position=row.get("position","bottom"),accent=row.get(lang+"_accent",""))
        out.append(cue)
    return out


def ass(cues,style,width,height,font=FONT):
    need(font.strip() and not re.search(r'[,{}\\\r\n]',font), "specify a plain font family")
    def color(c):
        return "&H"+c[4:]+c[2:4]+c[:2]+"&"
    fg,accent,border,shadow = map(color,COLORS[style])
    portrait=height>width
    z = round(width*.087 if portrait and style=="A1" else width*.069 if portrait else height*.078)
    margin = int(height*(.193 if portrait else .066))
    edge = round(z*(.07 if style=="B2" else .064),2)
    shade = round(z*(.055 if style=="B4" else .035),2)
    head=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Story,{font},{z},{fg[:-1]},&H000000FF,{border[:-1]},{shadow[:-1]},-1,0,0,0,100,100,0,0,1,{edge},{shade},2,24,24,{margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    for c in cues:
        t=c["text"]
        # Keep long foreign-language lines inside a safe width. Require a rewrite if too dense.
        units=max(sum(1 if unicodedata.east_asian_width(ch) in "WF" else .57 for ch in ln)
                  for ln in t.splitlines())
        fx=c.get("emphasis","none")
        target=round(z*c.get("scale",1))
        limit=int(width*(.92 if not portrait else .83)/max(.01,units*.78))
        size=min(target,int(limit/1.09) if fx=="pop" else limit)
        need(size>=z*.70,"caption too long, split it or add a line break")
        loc=8 if c.get("position")=="top" else 2
        mark=c.get("accent")
        if mark:
            t=t.replace(mark,"{\\c"+accent+"}"+mark+"{\\c"+fg+"}",1)
        t=t.replace("\n",r"\N")
        tag="{\\an"+str(loc)+"\\fs"+str(size)+"}"
        if c["end"]-c["start"] >= .24:
            if fx=="pop":
                tag=tag[:-1]+r"\fscx82\fscy82\t(0,82,\fscx109\fscy109)\t(82,164,\fscx100\fscy100)}"
            elif fx=="fade":
                tag=tag[:-1]+r"\fad(40,45)}"
        vm=int(height*(.108 if portrait else .06)) if loc==8 else margin
        head+=f'Dialogue: 0,{stamp(c["start"],100)},{stamp(c["end"],100)},Story,,0,0,{vm},,{tag}{t}\n'
    return head


def render(source,dest,cues,style,font=FONT):
    info, duration = probe(source,"video")
    cues=clean(cues,duration)
    write(dest/"captions.srt",srt(cues))
    write(dest/"captions.ass",ass(cues,style,info["width"],info["height"],font))
    clip=dest/"captioned.mp4"
    result=run(["ffmpeg","-nostdin","-hide_banner","-loglevel","warning","-xerror",
                "-protocol_whitelist","file,pipe","-i",source.resolve(),
                "-vf","ass=captions.ass","-map","0:v:0","-map","0:a:0?",
                "-c:v","libx264","-threads","3","-preset","fast","-crf","16",
                "-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",
                "-map_metadata","-1","-n",clip.resolve()],cwd=dest)
    need("failed to find any fallback" not in result.stderr.lower(),
         "missing glyphs, install a font covering the caption language")
    after, end = probe(clip,"video")
    need(abs(duration-end)<.05 and (not info.get("nb_frames") or
         after.get("nb_frames")==info["nb_frames"]), "timing changed on caption export")
    return clip


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("output",type=Path,help="new output directory")
    p.add_argument("--style",choices=STYLES,required=True)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--srt",type=Path,help="UTF-8 SRT for your own clip")
    g.add_argument("--json",type=Path,help="clip-local captions array or object with captions")
    g.add_argument("--example",choices=["zh","en"],help="use matching demo timeline only")
    p.add_argument("--font",default=FONT)
    a=p.parse_args()
    target=a.output.resolve()
    need(not target.exists() and ROOT not in target.parents,"choose a new external folder")
    if a.srt:
        cues=read_srt(a.srt)
    elif a.json:
        data=load(a.json)
        cues=data["captions"] if isinstance(data,dict) else data
    else:
        need(a.style in LOCAL_STYLES, "use --srt or --json for this style")
        _,dur=probe(a.source,"video")
        need(abs(dur-(10 if a.style=="A1" else 20))<.05,"duration inconsistent with example")
        cues=example(a.style,a.example)
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as stage:
        render(a.source,Path(stage),cues,a.style,a.font)
        Path(stage).rename(target)
    print(target/"captioned.mp4")


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,KeyError,TypeError,AttributeError) as e:
        sys.exit("Captions: "+str(e))
