"""Offline shot book. All reading and expansion work without JavaScript."""
from html import escape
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
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{title} · 分镜手册</title><style>{_CSS}</style></head>
<body class="{orientation}"><main>
<header id="top"><span>动物视频导演　/　分镜手册</span>
<nav><a href="#gallery">分镜</a><a href="#sources">素材提示词</a></nav></header>
<div class="heading"><h1>{title}</h1>
<span>{_e(book["style"])}　·　{_e(book["ratio"])}　·　{_e(book["fps"])} fps</span></div>
<p class="stats">成片计划 <b>{_time(book["seconds"])}</b> 秒　 <b>{len(shots)}</b> 个分镜　
<b>{len(takes)}</b> 条素材　 素材合计 <b>{_time(book["source_seconds"])}</b> 秒</p>
{("<p>" + _e(book["note"]) + "</p>") if book.get("note") else ""}
<details class="guide"><summary>全片设定</summary>{_rows(book["globals"].items())}</details>
<section id="gallery"><div class="heading"><h2>分镜顺序</h2><span>点开画面看完整提示词</span></div>
<nav class="track" aria-label="按成片顺序跳转">{"".join(marks)}</nav>
<div class="grid">{"".join(cards)}</div></section>
<section id="sources"><h2>按拍摄素材整理</h2>
<p>同一条素材可以剪进多个分镜。这里按原片时间排列动作，拍摄前请核对首帧和时长。</p>
{"".join(packages)}</section>
<footer><a href="#top">返回片头 ↑</a><a href="#gallery">回到分镜 ↑</a></footer>
</main><script>{_JS}</script></body></html>'''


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
