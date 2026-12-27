"""Offline shot book. All reading and expansion work without JavaScript."""
from html import escape
import json
import re


def _e(value):
    return escape(str(value), quote=True)


def _time(value):
    return f"{float(value):.3f}".rstrip("0").rstrip(".")


def _span(a, b):
    return f"{_time(a)}–{_time(b)} 秒"


def _rows(rows):
    return "<dl>" + "".join(
        f"<div><dt>{_e(label)}</dt><dd>{_e(value)}</dd></div>" for label, value in rows
    ) + "</dl>"


def _prompt(name, text):
    return (f'<section class="prompt"><h4>{_e(name)}'
            '<button hidden type="button">复制</button></h4>'
            f'<pre tabindex="0">{_e(text)}</pre></section>')


def _frame(shot):
    src = shot.get("image")
    if isinstance(src, str) and re.fullmatch(r"data:image/(?:jpeg|png|webp);base64,[A-Za-z0-9+/]+=*", src):
        label = _e(shot.get("image_label") or "分镜配图")
        return (f'<span class="frame"><img src="{src}" alt="{label} · {_e(shot["id"])}"></span>'
                f'<span class="label">{label}</span>')
    return '<span class="frame missing">待配图</span><span class="label">文字分镜</span>'


def _shot(shot, index, take_index):
    take = _e(shot["take"])
    lines = [("开场", shot["before"]), ("落点", shot["after"]), ("声音", shot["sound"])]
    pair = ""
    if shot.get("last_image"):
        pair = ('<section class="references"><h3>拍摄参考 · 核对机位、支点和物体大小</h3>'
                '<div class="pair"><div>'+_frame(dict(shot, image_label="首帧"))+'</div><div>'+
                _frame(dict(shot, image=shot["last_image"], image_label="尾帧"))+'</div></div></section>')
    if "planned_src" in shot:
        lines.append(("拍摄稿", _span(*shot["planned_src"])+"，下方提示词保留开拍前的动作时间。"))
    if shot.get("native_ambience"):
        lines.append(("现场声要求", shot["native_ambience"]))
    if shot["lines"]:
        lines.append(("台词与字幕", "\n".join(shot["lines"])))
    lines.append(("验收", shot["check"]))
    drafts = ""
    if shot.get("drafts"):
        drafts = '<section><h3>备选拆法</h3><p>先检查两段能否接上。下列草案没有加入拍摄清单。</p>'
        for i, part in enumerate(shot["drafts"], 1):
            label = f'第 {i} 段 · 原素材 {_span(*part["src"])}'
            drafts += _prompt(label, part["prompt"])
        drafts += "</section>"
    return f'''<details class="shot" id="shot-{index}">
<summary>
<span class="cue"><b>{_e(shot["id"])}</b><span>{_span(shot["start"], shot["end"])}</span></span>
{_frame(shot)}
<span class="action">{_e(shot["action"])}</span>
<span class="intent">{_e(shot["purpose"])}</span>
<span class="meta">素材 {take}　{_span(*shot["src"])}<span class="expand"></span></span>
</summary>
<div class="inside">{pair}
<section><h3>导演笔记</h3>{_rows(lines)}
<a href="#take-{take_index}">查看 {take} 整条提示词 ↘</a></section>
<section><h3>逐镜设计</h3>{_rows(shot["fields"].items())}</section>
<div class="pair">{_prompt("首帧提示词", shot["opening"])}{_prompt("动作提示词", shot["motion"])}</div>{drafts}
</div></details>'''


def _rehearsal(book):
    """Pass only current-cut timings and simulated dialogue, never notes or image blobs."""
    plan = book["rehearsal"]
    total = book["seconds"]
    opening = min(total, float(plan.get("opening") or 3))
    peak = plan.get("peak")
    pairs = plan.get("exchanges", [])
    switches = ""
    if pairs:
        choices = "".join(f'<option value="{i}">第 {i+1} 段 · {_span(*p)}</option>'
                          for i,p in enumerate(pairs))
        switches = ('<select id="rv-pair" aria-label="单看搭档的动作和回应">'
                    '<option value="">搭档片段 · 全片</option>'+choices+'</select>')
    shots = []
    for shot in book["shots"]:
        # Beats start at the original shot's in-point, not the edited one.
        start, end = shot["src"]
        original = shot.get("planned_src", shot["src"])[0]
        beats = [[round(shot["start"] + a + original - start, 8),
                  round(shot["start"] + b + original - start, 8), text]
                 for a, b, text in shot["beats"] if original + b > start and original + a < end]
        shots.append(dict(end=shot["end"], beats=beats))
    cues = [{k: c.get(k) for k in ("start", "end", "kind", "speaker", "text")} for c in plan.get("cues", [])]
    data = json.dumps(dict(shots=shots, opening=opening, peak=peak, cues=cues, total=total, pairs=pairs),
                      ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    return f'''<section id="rehearsal" hidden aria-label="分镜预演" data-plan="{_e(data)}">
<div class="rv-title"><strong>分镜预演</strong><span id="rv-index"></span>
<button id="rv-room" type="button">暗场试看</button></div>
<div class="rv-stage"><img id="rv-image" alt="镜头参考图" hidden><span id="rv-empty"></span></div>
<div class="rv-copy"><p id="rv-action"></p><p id="rv-line"></p></div>
<div class="rv-seek"><button id="rv-play" type="button">播放</button>
<input id="rv-time" aria-label="预演进度，单位秒" type="range" min="0" step="any" value="0">
<span id="rv-clock"></span></div>
<div class="rv-tools"><button id="rv-reset" type="button">回到开头</button>
<button id="rv-open" type="button">只看前 {_time(opening)} 秒</button>
<button id="rv-peak" type="button">跳到高潮</button>
<select id="rv-mode" aria-label="预演信息">
<option value="bare">纯画面</option><option value="action">看动作</option>
<option value="lines" selected>动作和台词</option></select>{switches}</div>
<p class="rv-hint">按剪辑时间切换静态参考图。动作和台词为文字模拟，无声，实际表演需拍后核对。</p>
</section>'''


def render(book):
    """Render a portable HTML document from a compiled, ordered shot book."""
    shots, takes = book["shots"], book["takes"]
    by_take = {key: i for i, key in enumerate(takes, 1)}
    marks, cards = [], []
    links = {key: [] for key in takes}
    for i, shot in enumerate(shots, 1):
        take, label = shot["take"], _e(shot["id"])
        duration = float(shot["end"]) - float(shot["start"])
        span = _span(shot["start"], shot["end"])
        marks.append(f'<a href="#shot-{i}" style="flex-grow:{duration:g}" '
                     f'title="{label} · {span}" aria-label="{label} · {span}">{i:02}</a>')
        cards.append(_shot(shot, i, by_take[take]))
        links[take].append(f'<a href="#shot-{i}">{label}</a>')
    packages = []
    for key, text in takes.items():
        packages.append(f'<details class="take" id="take-{by_take[key]}">'
                        f'<summary><b>{_e(key)}</b>　{len(links[key])} 个剪辑镜头</summary>'
                        f'<div class="source">对应分镜　{"　".join(links[key])}</div>'
                        f'{_prompt("整条素材提示词", text)}</details>')
    title = _e(book["title"])
    orientation = "portrait" if book["ratio"] == "9:16" else "landscape"
    rehearsal = _rehearsal(book) if book.get("rehearsal") else ""
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{title} · 分镜手册</title><style>{_CSS}{_PLAYER_CSS if rehearsal else ""}</style>{_EARLY if rehearsal else ""}</head>
<body class="{orientation}"><main>
<header id="top"><span>动物视频导演　/　分镜手册</span>
<nav><a href="#gallery">分镜</a><a href="#sources">素材提示词</a></nav></header>
<div class="heading"><h1>{title}</h1>
<span>{_e(book["style"])}　·　{_e(book["ratio"])}　·　{_e(book["fps"])} fps</span></div>
<p class="stats">成片计划 <b>{_time(book["seconds"])}</b> 秒　 <b>{len(shots)}</b> 个分镜　
<b>{len(takes)}</b> 条素材　 素材合计 <b>{_time(book["source_seconds"])}</b> 秒</p>
{rehearsal}
{("<p>" + _e(book["note"]) + "</p>") if book.get("note") else ""}
<details class="guide"><summary>全片设定</summary>{_rows(book["globals"].items())}</details>
<section id="gallery"><div class="heading"><h2>分镜顺序</h2><span>点开画面看完整提示词</span></div>
<nav class="track" aria-label="按成片顺序跳转">{"".join(marks)}</nav>
<div class="grid">{"".join(cards)}</div></section>
<section id="sources"><h2>按拍摄素材整理</h2>
<p>同一条素材可以剪进多个分镜。这里按原片时间排列动作，拍摄前请核对首帧和时长。</p>
{"".join(packages)}</section>
<footer><a href="#top">返回片头 ↑</a><a href="#gallery">回到分镜 ↑</a></footer>
</main><script>{_JS}{_PLAYER_JS if rehearsal else ""}</script></body></html>'''


_CSS = """
:root{color-scheme:light;--ink:#192e2b;--teal:#205f56;--rust:#a34322;--dim:#54625f;--rule:#d7d7cc;--paper:#faf8f1}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 system-ui,"PingFang SC","Microsoft YaHei",sans-serif;overflow-wrap:anywhere}
main{max-width:1470px;margin:auto;padding:24px clamp(14px,4vw,58px) 52px}
a{color:var(--teal);text-decoration-thickness:1px;text-underline-offset:4px}
a:hover,summary:hover{color:var(--rust)}
:focus-visible{outline:3px solid #c0592b;outline-offset:3px}
header,footer,.heading,.cue,.meta,h4{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
header,footer{padding:10px 0 15px;font-size:.86rem;font-weight:650}
header{border-bottom:2px solid var(--ink)}
header span{color:var(--rust);letter-spacing:.08em}
header a+a{margin-left:20px}
.heading{align-items:baseline}
.heading span,.stats,.intent,.meta,.source,#sources p{color:var(--dim)}
.heading span,.meta,.source{font-size:.85rem}
h1,h2,h3,h4,p,dl,dd,pre{margin:0}
h1{font:800 clamp(32px,5.4vw,68px)/1.18 "Noto Serif CJK SC",STSong,serif;margin-top:24px}
h2{font-size:1.38rem}h3{font-size:1.08rem}h4{margin-bottom:9px}
.stats{margin:12px 0 21px;font-size:.95rem}
.stats b,.cue b,.take b{font-weight:750;color:var(--rust);font-variant-numeric:tabular-nums}
.guide,.take{border-top:1px solid var(--rule);padding:12px 0}
.guide{border-bottom:1px solid var(--rule)}
summary,button{cursor:pointer}
summary{list-style:none;font-weight:650}
summary::-webkit-details-marker{display:none}
.guide>summary::after,.take>summary::after,.expand::before{content:"＋";float:right;color:var(--teal)}
details[open]>summary::after,.shot[open] .expand::before{content:"−"}
.shot[open]>summary::after{content:none}
#gallery,#sources{margin:26px 0 32px}
.references{grid-column:1/-1}.references .frame{margin-top:12px}.track{display:flex;gap:3px;overflow:auto;margin:13px 0 18px;padding:4px 2px}
.track a{padding:6px;min-width:40px;flex-basis:0;text-align:center;font:600 13px/1.6 ui-monospace,monospace;color:white;background:var(--teal);text-decoration:none;border-radius:3px}
.track a:nth-child(even){background:#324642}
.track a:hover,.track a[aria-current=true]{background:var(--rust)}
.grid,.inside,.pair,.guide dl{display:grid;gap:20px}
.grid{grid-template-columns:repeat(3,minmax(0,1fr));align-items:start}
.portrait .grid{grid-template-columns:repeat(4,minmax(0,1fr))}
.shot{background:#fffefa;border:1px solid var(--rule);border-radius:10px;min-width:0}
.shot[open]{grid-column:1/-1;border-color:var(--teal);box-shadow:0 7px 24px #263b3010}
.shot summary{padding:14px;position:relative}
.cue{margin-bottom:10px;font:600 .9rem/1.5 ui-monospace,monospace}
.cue b{font-size:1.05rem}
.frame{display:grid;grid-template:minmax(0,1fr)/minmax(0,1fr);place-items:center;width:100%;aspect-ratio:16/9;background:#eae8df;overflow:hidden;border-radius:5px}
.frame img{display:block;width:100%;height:100%;min-height:0;min-width:0;object-fit:contain}
.portrait .frame{aspect-ratio:9/16;max-height:58vh;margin:auto}
.missing{color:var(--dim);font-weight:400;letter-spacing:.12em}
.label,.action,.intent{display:block}
.label{font-size:.76rem;color:var(--rust);margin:9px 0 3px}
.action{font-size:1.05rem;line-height:1.5}
.intent{font-size:.9rem;font-weight:400;margin:5px 0 11px}
.meta{border-top:1px solid var(--rule);padding-top:9px;font-weight:500;font-variant-numeric:tabular-nums}
.expand::after{content:"详情";margin-right:7px}.shot[open] .expand::after{content:"收起"}
.inside{padding:0 18px 18px;grid-template-columns:minmax(0,1fr) minmax(0,2fr)}
.pair,.guide dl{grid-template-columns:repeat(2,minmax(0,1fr))}
.pair{grid-column:1/-1}
dl{margin:10px 0}
dl div{border-top:1px solid var(--rule);padding:9px 0;font-size:.92rem}
dt{font-weight:700;color:var(--teal)}
dd,pre{white-space:pre-wrap}
.guide dl{row-gap:0}
.prompt{min-width:0;padding:16px;background:#efeee6;border-radius:7px}
pre{font:inherit;font-size:.93rem;line-height:1.8;overflow-wrap:anywhere}
button{font:inherit;font-size:.81rem;background:var(--teal);color:white;border:0;border-radius:5px;padding:6px 12px}
#sources p{margin:6px 0 15px}.source{margin:12px 0}
footer{border-top:2px solid var(--ink)}
@media(min-width:801px){
.shot[open] summary{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);column-gap:24px;align-content:start;padding:18px}
.shot[open] .frame{grid-column:1;grid-row:1/6;width:100%;align-self:center}
.shot[open] summary>span:not(.frame){grid-column:2;align-self:end}
.shot[open] .meta{align-self:start}
dl div{display:grid;grid-template-columns:minmax(5em,22%) 1fr;gap:12px}
}
@media(max-width:1000px){.grid,.portrait .grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:800px){.inside,.pair,.guide dl{grid-template-columns:1fr}.inside,.pair{gap:15px}}
@media(max-width:630px){.grid,.portrait .grid{grid-template-columns:1fr}main{padding-top:12px}.heading{gap:4px}.stats{margin:8px 0 14px}.track a{min-width:36px}.prompt{padding:12px}}
@media print{body{background:white}main{padding:0}.grid{display:block}nav,button,footer{display:none!important}.shot{break-before:page;box-shadow:none!important}.frame{max-height:36vh}.pair{display:block}.prompt{margin-bottom:10px}dl div,.frame{break-inside:avoid}}
"""

_JS = """
const jump = () => {
 const target=document.getElementById(location.hash.slice(1));
 if(!target || target.tagName!=='DETAILS') return;
 target.open=true;
 target.querySelector('summary').focus({preventScroll:true});
 target.scrollIntoView({block:'start'});
 document.querySelectorAll('.track a').forEach(a=>a.setAttribute('aria-current',String(a.hash===location.hash)));
};
window.addEventListener('hashchange',jump);
document.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',()=>{
 if(a.hash===location.hash) jump();
}));
jump();
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||e.defaultPrevented||e.isComposing) return;
 if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight') return;
 const card=e.target.closest?.('.shot');
 if(!card||e.target.tagName!=='SUMMARY'||!getSelection()?.isCollapsed) return;
 const next=e.key==='ArrowLeft'?card.previousElementSibling:card.nextElementSibling;
 if(next){e.preventDefault();if(location.hash==='#'+next.id)jump();else location.hash=next.id;}
});
document.querySelectorAll('.prompt button').forEach(button=>{
 button.hidden=false;
 button.setAttribute('aria-live','polite');
 button.addEventListener('click',async()=>{
  const text=button.closest('.prompt').querySelector('pre');
  try{
   await navigator.clipboard.writeText(text.textContent);
   button.textContent='已复制';
  }catch{
   const range=document.createRange();range.selectNodeContents(text);
   const selection=getSelection();selection.removeAllRanges();selection.addRange(range);
   button.textContent='已选中，请手动复制';
  }
  setTimeout(()=>button.textContent='复制',2600);
 });
});
let folded=[];
window.addEventListener('beforeprint',()=>{
 folded=Array.from(document.querySelectorAll('details:not([open])'));
 folded.forEach(d=>d.open=true);
});
window.addEventListener('afterprint',()=>folded.forEach(d=>d.open=false));
"""


_EARLY = """<script>
if(location.hash==='#opening'||location.hash==='#rehearsal'){
 document.documentElement.classList.add('rv-start');
 document.title='分镜预演';
}
</script>"""


_PLAYER_CSS = """
#rehearsal{margin:16px 0;padding:clamp(12px,2.5vw,24px);background:#132723;color:#fffef7;border-radius:11px;font-size:.93rem}
#rehearsal button,#rv-mode,#rv-pair{font:inherit;font-size:.88rem;padding:9px 13px;background:#29433f;color:white;border:none;border-radius:6px;cursor:pointer}
#rv-pair{max-width:100%;min-width:0}
#rehearsal button:hover,#rv-mode:hover{background:#38615a}
#rehearsal #rv-play{background:#ffba87;color:#192e2b;font-weight:700}
#rehearsal :focus-visible{outline-color:#ffba87}
.rv-title,.rv-seek,.rv-tools{display:flex;align-items:center;gap:10px}
.rv-title strong{font-size:1.12rem}
#rv-index,.rv-hint{color:#b8cdc5;font-size:.82rem}
#rv-room,#rv-mode{margin-left:auto}
.rv-stage{display:grid;grid-template:minmax(0,1fr)/minmax(0,1fr);place-items:center;background:#0a1614;border-radius:5px;height:clamp(160px,44vw,49vh);margin:12px 0 8px}
.portrait .rv-stage{height:51vh}
#rv-image{width:100%;height:100%;min-height:0;min-width:0;object-fit:contain}
#rv-empty{color:#dbd5c8;line-height:1.8;text-align:center;white-space:pre-line}
.rv-copy{min-height:4.6em;text-align:center;max-width:68em;margin:auto}
.rv-bare .rv-copy{display:none}
#rv-line{font-size:1.12em;font-weight:600;color:#ffd7af;white-space:pre-line}
.rv-seek{font-variant-numeric:tabular-nums;font-size:.88rem;margin:9px 0}
#rv-time{min-width:0;width:100%;flex:1;accent-color:#ffba87;height:30px;cursor:pointer}
.rv-tools{border-top:1px solid #3a534e;padding-top:12px;flex-wrap:wrap}
.rv-hint{margin-top:12px}
@media screen{
.rv-start body{visibility:hidden;background:#0a1614}
body.rv-room{background:#0a1614}
body.rv-room main{padding:0}
body.rv-room main>:not(#rehearsal){display:none}
body.rv-room #rehearsal{margin:0;min-height:100vh;min-height:100dvh;border-radius:0}
body.rv-room .rv-stage{height:clamp(155px,100vh - 345px,65vh);height:clamp(155px,100dvh - 345px,65dvh)}
body.rv-room .rv-bare .rv-stage{height:clamp(155px,100vh - 280px,76vh);height:clamp(155px,100dvh - 280px,76dvh)}
}
@media(max-width:580px){
.rv-tools{display:grid;grid-template-columns:1fr 1fr;gap:7px}
#rv-mode{margin:0;text-align:center}
.rv-title{flex-wrap:wrap;gap:6px}
#rehearsal button,#rv-mode{padding:9px 6px;font-size:.82rem}
.rv-seek{font-size:.77rem;gap:7px}
.rv-hint{font-size:.75rem}
}
@media print{#rehearsal{display:none}}
"""


_PLAYER_JS = r"""
(() => {
 const el=id=>document.getElementById('rv-'+id);
 const panel=document.getElementById('rehearsal');
 const {shots,cues,total,opening,peak,pairs=[]}=JSON.parse(panel.dataset.plan);
 const pair=el('pair');
 const slider=el('time'), mode=el('mode'), img=el('image'), toggle=el('play');
 const refs=Array.from(document.querySelectorAll('.shot summary'),s=>s.querySelector('img'));
 const labels={dialogue:'对白',narration:'旁白',inner:'心声',caption:'字幕'};
 const firstLabel=el('open').textContent, title=document.querySelector('h1').textContent+' · 分镜手册';
 let time=0, begin=0, limit=total, clipped=false, raf=null, last=-1;
 function placeholder(text){
   img.hidden=true; el('empty').hidden=false; el('empty').textContent=text;
 }
 function show(t){
   time=Math.max(begin,Math.min(t,limit));
   // In-points are inclusive. Freeze on the last instant INSIDE the selection at its end.
   const point=Math.min(time,limit-1e-8);
   const i=shots.findIndex(s=>s.end>point);
   const bare=mode.value==='bare';
   slider.value=time;
   el('clock').textContent=time.toFixed(2)+' / '+limit.toFixed(2)+' 秒';
   el('index').textContent='镜头 '+(i+1)+' / '+shots.length;
   if(i!==last){
     last=i;
     const ref=refs[i];
     if(!ref){
       img.removeAttribute('src'); placeholder('本镜缺图\n仅可做文字预演');
     }else{
       el('empty').hidden=true; img.hidden=false; img.src=ref.src;
     }
   }
   panel.classList.toggle('rv-bare',bare);
   const beat=shots[i].beats.filter(([at])=>at<=point).pop();
   const over=end=>clipped && limit<total && end>limit;
   el('action').textContent=bare || !beat?'':over(beat[1])?'跨过开场的动作说明已隐藏':beat[2];
   el('line').textContent=mode.value!=='lines'?'':cues.filter(c=>c.start<=point && point<c.end)
     .map(c=>over(c.end)?'跨过开场的台词已隐藏':[labels[c.kind]||'台词',c.speaker,c.text].filter(Boolean).join('　')).join('\n');
 }
 function pause(){
   if(raf!==null) cancelAnimationFrame(raf);
   raf=null; toggle.textContent='播放';
 }
 function play(){
   if(raf!==null){pause();return;}
   if(time>=limit) show(begin);
   const start=performance.now()-time*1000;
   function tick(){
     show((performance.now()-start)/1000);
     if(time>=limit) pause(); else raf=requestAnimationFrame(tick);
   }
   toggle.textContent='暂停'; raf=requestAnimationFrame(tick);
 }
 function select(open,t=0,n=''){
   pause();
   clipped=open;
   if(pair) pair.value=n;
   [begin,limit]=n===''?[0,open?opening:total]:pairs[Number(n)];
   slider.min=begin;
   slider.max=limit;
   el('open').textContent=open?'切回全片':firstLabel;
   show(t);
 }
 function room(active){
   document.body.classList.toggle('rv-room',active);
   document.title=active?'分镜预演':title;
   el('room').textContent=active?'返回手册':'暗场试看';
   if(!active && mode.value==='bare') mode.value='action';
   show(time);
   panel.scrollIntoView({block:'start'});
 }
 img.onerror=()=>placeholder('配图无法显示\n仅可做文字预演');
 toggle.onclick=play;
 el('reset').onclick=()=>{pause();show(begin);};
 if(pair) pair.onchange=()=>{select(false,0,pair.value);play();};
 el('room').onclick=()=>{pause();room(!document.body.classList.contains('rv-room'));};
 el('open').onclick=()=>{
   select(!clipped);
   if(clipped){room(true);play();}
 };
 el('peak').hidden=!Number.isFinite(peak);
 el('peak').onclick=()=>select(false,peak);
 mode.onchange=()=>{if(mode.value==='bare') room(true);else show(time);};
 slider.oninput=()=>{pause();show(Number(slider.value));};
 document.addEventListener('visibilitychange',()=>{if(document.hidden) pause();});
 document.addEventListener('keydown',e=>{
   if(e.key==='Escape' && document.body.classList.contains('rv-room')){pause();room(false);}
 });
 function route(){
   if(location.hash==='#opening'||location.hash==='#rehearsal'){
     mode.value=refs.length && refs.every(Boolean)?'bare':'action';
     select(location.hash==='#opening');room(true);
   }else if(document.body.classList.contains('rv-room')){pause();room(false);}
 }
 panel.hidden=false;
 select(false);
 route();
 document.documentElement.classList.remove('rv-start');
 window.addEventListener('hashchange',route);
})();
"""
