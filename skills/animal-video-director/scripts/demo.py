#!/usr/bin/env python3
"""Rebuild a local specimen, including its own synchronized audio, in an empty project."""
import sys
sys.dont_write_bytecode=True
import argparse, shutil
from pathlib import Path
from types import SimpleNamespace as NS
from project import ROOT, LOCAL_STYLES, dump, init, job, load, need, plan, run
from finish import cut
import captions
import dub


def example(style):
    need(style in LOCAL_STYLES, "choose a local film with demo.py or use avd.py new --style-pilot")
    if style=="A1":
        return ("最佳观影位",10,7.04,"露天影院的蓝调暮色，暖黄灯串，木箱和帆船。",
                {"R1":"橙围巾白兔，长耳朵","R2":"黄围巾灰兔，紧张时左右探头","F":"绿马甲赤狐小贩"},
                [(0,"灰兔在看电影","看向银幕，眼睛映光","观众追踪到视线","眼神落点"),
                 (1.333333,"帆船可见","白兔跳箱，耳尖回弹","船被挡","检查脚掌和箱顶"),
                 (4,"看不清船","灰兔两次探头","灰兔垂耳","停顿是否读得出"),
                 (5.833333,"灰兔想看电影","狐狸推来空箱","灰兔有了垫脚箱","箱体不穿手"),
                 (7.25,"灰兔还在地面","蹬地腾空，落在箱面","两兔回到相对原高","落木声对帧"),
                 (8.75,"两兔都垫了箱","狐狸收钱","小贩得利","金币可见")])
    if style=="B2":
        return ("再存一颗",20,2.375,"暖色秋林与树洞，青绿色围巾，厚薄变化的线条与手绘光斑。",
                {"H":"金黄仓鼠，奶白脸颊，短爪，青绿围巾"},
                [(0,"一颗橡果藏在草间","拨开叶片，弯腰伸手","仓鼠拿起橡果","手爪托住坚果"),
                 (1.833333,"颊囊有余量","最后一颗塞进嘴里","脸颊变宽","坚果消失和鼓腮同步"),
                 (4.333333,"看见家门","冲进门框，两次尝试挤进屋","卡在门外","门框不随身体变宽"),
                 (8.375,"脸颊被挤压","用两爪挤压","橡果飞出","橡果离嘴时间"),
                 (11.25,"橡果还在空中","落地又弹起","橡果停在脚边","橡果的接触和弹跳"),
                 (13.458333,"橡果躺在外面","忍不住抓回去，再塞进嘴里","颊囊又一次鼓满","扑抓和吞咽有先后"),
                 (18.166667,"仓鼠再次卡住","镜头向后拉开","屋里早堆满橡果","结尾留足阅读时间")])
    return ("第一只刹车的企鹅",20,4.50,"蓝绿极光与雪原，像素画，队伍从左向右。",
            {"P":"红围巾领队","Q":"戴橙黄绒帽的幼企鹅","F":"跟随的小企鹅群"},
            [(0,"队伍保持间距","一队企鹅在冰上向右疾跑","领队开始分心","跑动周期错开"),
             (3.416667,"领队还在跑","雪花落上鼻尖，领队打喷嚏","领队刹车","特写前后方向一致"),
             (6.291667,"后排有惯性","前排刹车，后方依次挤紧","队尾无路可走","停止的位置逐次向后"),
             (11.5,"幼企鹅在队尾","伏低贴冰滑行","冲向雪坡","冰屑跟随接触点"),
             (13.708333,"上坡蓄力","滑出抛物线，飞过队伍","超过领队","腾空高度与影子对应"),
             (16.708333,"即将落雪","扑进雪中，探头叫一声","到达队首","落雪和叫声同步")])


def demo(a):
    dest=a.project.resolve()
    need(dest!=ROOT and ROOT not in dest.parents,"use an empty external project directory")
    folder=ROOT/"examples"/a.style.lower()
    title,seconds,cover,world,cast,beats=example(a.style)
    requested=a.voice
    if requested=="auto":
        requested="zh" if a.style in dub.DEMOS and a.lang=="zh" and not a.silent else "none"
    need(not a.silent or requested=="none","--silent cannot include a voice")
    need(requested!="zh" or a.style in dub.DEMOS,"no spoken track for this demo")
    if a.source:
        src=a.source.resolve()
        need(src.is_file(),"missing video")
    init(dest,NS(template=None,idea=title,style=a.style,ratio="16:9",mode="auto",
                 sound="silent" if a.silent else "mix",cast_from=None))
    film=load(dest/"film.json")
    film["speech"] = "inner" if requested=="zh" else "wordless"
    film.update(world=world,cast=cast,takes={"M01":dict(seconds=seconds,cast=list(cast),
                prompt="。".join(b[2] for b in beats))})
    times=[round(b[0]*24)/24 for b in beats]+[seconds]
    for i,(_,before,action,after,check) in enumerate(beats):
        film["shots"].append(dict(id=f"S{i+1:02}",take="M01",src=times[i:i+2],
                               before=before,action=action,after=after,check=check))
    film["captions"]=captions.example(a.style,a.lang) if a.lang!="none" else []
    if not a.silent:
        for role in ["foley","room" if a.style=="A1" else "score"]:
            audio=folder/(role+".m4a")
            shutil.copyfile(audio,dest/"audio"/audio.name)
            film["tracks"].append(dict(role=role,file="audio/"+audio.name,at=0,seconds=seconds,db=0))
    if requested=="zh":
        stem=folder/"voice-zh.m4a"
        shutil.copyfile(stem,dest/"audio"/stem.name)
        film["tracks"].append(dict(role="voice",file="audio/"+stem.name,at=0,seconds=seconds,db=0))
    print("Speech:",requested,flush=True)
    dump(dest/"film.json",film)
    plan(dest,film)
    if not a.source:
        src=dest/"assets"/"picture.mp4"
        if a.style=="A1":
            cmd=[sys.executable,folder/"render.py","--output",src,"--width","1920" if a.hd else "1280","--threads","4","--samples","3" if a.hd else "2"]
        elif a.style=="B2":
            cmd=["bash",folder/"render.sh",src,"1920" if a.hd else "1600","24","20"]
        else:
            cmd=[sys.executable,folder/"relay.py","--out",src]
            if a.twilight:
                cmd.append("--twilight")
        print("Rendering",title,flush=True)
        run(cmd)
    job(dest,film,NS(cmd="ingest",take="M01",file=src,job=None,replace=False))
    result=cut(dest,film,NS(version="v01",preview=None,mute=False,burn=bool(film['captions']),font=a.font,hd=a.hd,cover=cover))
    if "captioned" in result:
        print(result["captioned"])
        print(result["srt"])
        if result["caption_warnings"]:
            print("Check subtitles:",result["caption_warnings"])
    print(result["path"])
    if result["warnings"]:
        print("Check:",result["warnings"])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("style",choices=LOCAL_STYLES)
    p.add_argument("project",type=Path)
    p.add_argument("--source",type=Path,help="same timed example, already rendered without sound")
    p.add_argument("--lang",choices=("zh","en","none"),default="zh",help="story caption language")
    p.add_argument("--voice",choices=("auto","zh","none"),default="auto",
                   help="auto adds Mandarin on Chinese A1/B2 demos. Select none for effects and score only.")
    p.add_argument("--font",default=captions.FONT)
    p.add_argument("--silent",action="store_true")
    p.add_argument("--twilight",action="store_true",help="B4 alternate palette")
    p.add_argument("--hd",action="store_true",help="export at 1080p")
    try:
        args=p.parse_args()
        need(not args.twilight or (args.style=="B4" and not args.source),"twilight needs a B4 render")
        demo(args)
    except (ValueError,OSError,KeyError) as e:
        sys.exit("AVD: "+str(e))
