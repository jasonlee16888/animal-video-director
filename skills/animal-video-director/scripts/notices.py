"""Compose in-story portrait notifications in edit time, independently of dialogue."""
import re
from dataclasses import dataclass

from captions import stamp
from project import need, number


def plain(value, limit):
    need(isinstance(value, str) and value.strip() and value.isprintable()
         and not re.search(r"[{}\\]",value) and len(value) <= limit,
         f"notice text needs 1 to {limit} plain characters, no ASS formatting")


def validate(f, duration):
    cards = f.get("notices", [])
    need(isinstance(cards, list), "notices must be a list")
    if not cards:
        return
    need(f.get("ratio") == "9:16", "notices require 9:16")
    previous = 0
    for row in cards:
        need(isinstance(row,dict) and not set(row)-{
            "start","end","clock","sender","avatar","text","reply","reply_at"
        }, "unknown notice fields")
        t = number(row.get("start"), "notice start")
        u = number(row.get("end"), "notice end")
        need(previous <= t and u-t >= .60-1e-8 and u <= duration+1e-8,
             "notices must be ordered, at least 0.60s long, non-overlapping and inside the film")
        plain(row.get("sender"), 6)
        need(row.get("avatar","initial") in ("initial","bear"), "unknown notice avatar")
        clock = row.get("clock")
        need(isinstance(clock,str) and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]",clock),
             "notice clock needs HH:MM")
        if "text" in row:
            plain(row["text"], 11)
        if "reply" in row or "reply_at" in row:
            need("text" in row and "reply" in row and "reply_at" in row,
                 "use a notice reply and reply_at together after a message")
            plain(row["reply"], 11)
            at = number(row["reply_at"],"notice reply")
            need(t+.35-1e-8 <= at <= u-.5+1e-8, "allow 0.35s before and 0.5s after notice reply")
        previous = u


HEADER="""[Script Info]
Title: Story notifications
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
PlayResX: 720
PlayResY: 1280
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: UI,Noto Sans CJK SC,46,&H00172C29,&H00172C29,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def paint(h):
    return '&H'+h[4:]+h[2:4]+h[:2]+'&'
def rect(x,y,w,h,r):
    # cubic rounded rectangle
    k=round(r*.4477); u=x+w; v=y+h
    return f'm {x+r} {y} l {u-r} {y} b {u-k} {y} {u} {y+k} {u} {y+r} l {u} {v-r} b {u} {v-k} {u-k} {v} {u-r} {v} l {x+r} {v} b {x+k} {v} {x} {v-k} {x} {v-r} l {x} {y+r} b {x} {y+k} {x+k} {y} {x+r} {y}'
def disk(x,y,r,h=None):
    h=h or r
    q=round(.5523*r); s=round(.5523*h)
    return f'm {x} {y-h} b {x+q} {y-h} {x+r} {y-s} {x+r} {y} {x+r} {y+s} {x+q} {y+h} {x} {y+h} {x-q} {y+h} {x-r} {y+s} {x-r} {y} {x-r} {y-s} {x-q} {y-h} {x} {y-h}'
def pair(x,y,r,h=None):
    return disk(x,y,r,h)+' '+disk(88-x,y,r,h)

# The avatar is hand-drawn as an 88-unit round office badge.
BEAR=[
    ('206057',disk(44,44,44)),
    ('438679',disk(44,45,40)),
    ('203533','m 16 78 b 18 54 70 54 72 78 b 56 91 32 91 16 78'),
    ('FFF3D7','m 31 62 l 57 62 44 84'),
    ('AB4227','m 38 68 l 50 68 47 73 49 78 44 84 39 78 41 73'),
    ('6A3C28',pair(20,23,11)),
    ('CC8452',pair(20,23,7)),
    ('F4A56A',pair(20,23,4)),
    ('6A3C28','m 44 13 b 62 13 75 29 75 47 75 63 61 68 44 68 27 68 13 63 13 47 13 29 26 13 44 13'),
    ('BB7440','m 44 15 b 60 15 73 29 73 46 73 59 61 65 44 65 27 65 15 59 15 46 15 29 28 15 44 15'),
    ('CE8753','m 19 34 b 27 8 60 8 69 34 49 37 33 37 19 34'),
    ('EDD9B1',disk(44,53,15,11)),
    ('30241D','m 37 49 b 37 45 51 45 51 49 51 55 37 55 37 49'),
    ('5B3424',rect(39,56,10,2,1)),
    ('41281A','m 22 30 l 35 34 35 31 24 27 m 66 30 l 53 34 53 31 64 27'),
    ('31241F',pair(31,40,3,4)),
    ('FFF7D4',disk(30,39,1)+' '+disk(56,39,1)),
    ('E69768',pair(23,49,4,2)),
]
@dataclass
class El:
    layer: int
    x: int
    y: int
    color: str
    body: str
    pre: str
    delay: float=0
    opacity: int=255
    kind: str='base'

def draw(layer,x,y,c,shape,blur=0,delay=0,opacity=255,kind='base'):
    return El(layer,x,y,c,shape,rf'\an7\p1\blur{blur}',delay,opacity,kind)

def txt(layer,x,y,c,words,size,bold=True,delay=0,face='Noto Sans CJK SC',align=4,kind='base'):
    return El(layer,x,y,c,words,rf'\an{align}\fn{face}\b{int(bold)}\fs{size}',delay,255,kind)


def card(row, begin, stop):
    start,end = row["start"],row["end"]
    online = "text" not in row
    sender = row["sender"]
    last = "reply" in row
    again = row.get("reply_at")
    y = 47
    extra = max(0, len(sender)-2)
    w = 454+extra*32 if online else 580
    x = (720-w)//2
    elements = []
    def plate(h,k):
        return [draw(0,x,y+9,'371B0F',rect(0,0,w,h,33),13,opacity=52,kind=k),
                draw(1,x,y+3,'371B0F',rect(0,0,w,h,33),4,opacity=30,kind=k),
                draw(2,x,y,'FFFCF4',rect(0,0,w,h,33),opacity=249,kind=k)]
    if row.get("avatar", "bear" if sender=="老板" else "initial") == "bear":
        for i,(c,shape) in enumerate(BEAR):
            if online:
                avatar=draw(3+i,x+15,y+13,c,shape,delay=.015)
                avatar.pre+=r'\fscx75\fscy75'
            else:
                avatar=draw(3+i,x+24,y+21,c,shape,delay=.015)
            elements.append(avatar)
    else:
        cx,cy,r = (x+48,y+46,33) if online else (x+68,y+65,44)
        elements += [draw(3,cx,cy,'206057',disk(0,0,r),delay=.015),
                     txt(4,cx,cy,'FFF8DA',sender.strip()[0],round(r*1.7),delay=.015,align=5)]

    if online:
        dot = x+193+extra*32
        elements += [
            txt(30,x+101,y+45,'1D3530',sender,50 if not extra else 43,delay=.025),
            draw(30,dot,y+46,'27AE75',disk(0,0,7),delay=.050),
            txt(30,dot+20,y+45,'256F58','已上线',46,True,.050),
            txt(30,x+w-27,y+46,'6E756D',row["clock"],29,False,.035,align=6),
        ]
    else:
        dot = x+214+extra*31
        elements += [
            txt(30,x+133,y+38,'1D3530',sender,43,delay=.025),
            draw(30,dot,y+39,'259A65',disk(0,0,6),delay=.050),
            txt(30,dot+15,y+38,'28735B','在线',33,False,.050),
            txt(30,x+w-29,y+39,'6E756D',row["clock"],29,False,.035,align=6),
            txt(31,x+132,y+86,'192D27',row["text"],55 if len(row["text"])<=10 else 52,True,.095),
        ]
    if last:
        elements.append(txt(32,x+132,y+133,'B54422',row["reply"],
                            56 if len(row["reply"])<=10 else 52,kind='reply'))

    records = []
    def put(el,t,u,dy,dy2,fi=0,fo=0):
        # Preserve motion in previews that start partway through an entrance or exit.
        a,b = max(t,begin),min(u,stop)
        if a>=b or round((a-begin)*100) >= round((b-begin)*100):
            return
        def offset(at):
            return el.y+round(dy+(dy2-dy)*(at-t)/(u-t))
        sy,ey = offset(a),offset(b)
        motion=rf'\move({el.x},{sy},{el.x},{ey})' if sy!=ey else rf'\pos({el.x},{sy})'
        fade = ''
        if fi:
            span = round(1000*(b-a))
            left = max(0,fi-round((a-t)*1000))
            duration = min(span,left)
            first = round(255*left/fi)
            final = round(255*(left-duration)/fi)
            fade = rf'\fade({first},{final},{final},0,{duration},{span},{span})'
        if fo:
            span = round(1000*(b-a))
            lead = max(0,round((u-a)*1000)-fo)
            first = max(0,round(255*(1-(u-a)*1000/fo)))
            final = max(0,round(255*(1-(u-b)*1000/fo)))
            fade = rf'\fade({first},{first},{final},0,0,{min(lead,span)},{span})'
        style=el.pre+motion+rf'\c{paint(el.color)}\1a&H{255-el.opacity:02X}&'+fade
        records.append((a-begin,b-begin,el.layer,'{'+style+'}'+el.body))
    def arrival(el):
        s=start+el.delay
        put(el,s,start+.14,-43 if el.delay<.08 else -7,3,fi=min(95,round((.14-el.delay)*1000)))
        put(el,start+.14,start+.26,3,0)
    def leave(el):
        put(el,end-.19,end-.12,0,-3)
        put(el,end-.12,end,-3,-30,fo=120)
    for el in elements:
        if el.kind=='reply':
            put(el,again+.03,again+.19,9,0,fi=105)
            put(el,again+.19,end-.19,0,0)
        else:
            arrival(el)
            put(el,start+.26,end-.19,0,0)
        leave(el)
    for el in plate(92 if online else 130,'paper'):
        arrival(el)
        put(el,start+.26,again if last else end-.19,0,0)
        if not last: leave(el)
    if last:
        for i,ht in enumerate([143,162,173,179]):
            for el in plate(ht,'paper'):
                put(el,again+.04*i,again+.04*(i+1),0,0)
        for el in plate(177,'paper'):
            put(el,again+.16,end-.19,0,0)
            leave(el)
    return records


def ass(f, start, end):
    """Return a standalone ASS track in the local time of [start, end)."""
    validate(f,float("inf"))
    if not f.get("notices"):
        return ""
    need(number(start)<number(end), "invalid notice preview range")
    lines = []
    for row in f["notices"]:
        if row["start"] < end and row["end"] > start:
            for t,u,layer,body in sorted(card(row,start,end)):
                lines.append(f'Dialogue: {layer},{stamp(t,100)},{stamp(u,100)},UI,,0,0,0,,{body}\n')
    return HEADER+"".join(lines) if lines else ""
