#!/usr/bin/env python3
"""Animal Video Director. Local CLI. This program never signs in or submits a paid request."""
import sys
sys.dont_write_bytecode=True
import argparse
import json
import shutil
import os
from pathlib import Path
from project import (ROOT,STYLES,FORMATS,MODES,init,load,lock,plan,job,need,run)
from finish import cut,review
import flow
import series
import publicity
import dailies
import performance
import looks
import realism
import photography
import speech
import story
import director
import formation
import beats


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="cmd",required=True)
    def sub(name,help):
        q=subs.add_parser(name,help=help)
        q.add_argument("project",type=Path)
        return q
    subs.add_parser("doctor",help="check tools")
    subs.add_parser("styles",help="list twelve styles and example aspect ratios")
    q=sub("new","initialize an episode from an idea, existing cast or storyboard")
    q.add_argument("--idea",default="")
    q.add_argument("--story",action="store_true",help="author an input-led film with story review before shooting")
    starter=q.add_mutually_exclusive_group()
    starter.add_argument("--template",choices=["cinema","flow-test","overtime","five-minutes","holiday","director"])
    starter.add_argument("--style-pilot",choices=tuple(looks.LOOKS),help="sample board and first frames (8 or 16 seconds)")
    starter.add_argument("--cast-preset",choices=["hamster"],help="new story with the office hamster")
    q.add_argument("--style",choices=STYLES)
    q.add_argument("--photography", choices=tuple(photography.PROFILES),
                   help="camera treatment for a new A2 idea, otherwise infer from the brief")
    q.add_argument("--ratio",choices=FORMATS)
    q.add_argument("--mode",choices=MODES,default="plan")
    q.add_argument("--sound",choices=("silent","mix"),default="mix")
    q.add_argument("--speech-mode", choices=speech.MODES, help="override automatic voice direction")
    q.add_argument("--no-subtitles",action="store_true",help="create a story without on-screen captions")
    q.add_argument("--story-beat", choices=tuple(speech.BEATS), help="what the sound contributes to the scene")
    starter.add_argument("--cast-from",metavar="PROJECT")
    sub("plan","validate film.json, write prompts, board and edit list")
    q=sub("adapt","export a provider-neutral or capability-specific prompt package without submitting")
    q.add_argument("--target", choices=director.TARGETS, required=True)
    q.add_argument("--max-chars",type=int,help="fail closed if any source prompt exceeds this many characters")
    sub("status","show media gaps, uncertain jobs and credit exposure")
    q=sub("budget","record an already approved credit cap")
    q.add_argument("amount",type=float)
    q.add_argument("--max-generations", type=int, help="approved cumulative generation count for this project")
    q=sub("hold","reserve one externally quoted take before the agent submits it")
    q.add_argument("id")
    q.add_argument("take")
    q.add_argument("credits",type=float)
    q.add_argument("--model",required=True)
    q.add_argument("--retake",action="store_true")
    q=sub("job","record submission state or reconcile a charge")
    q.add_argument("id")
    q.add_argument("state",choices=("submitted","uncertain","spent","void"))
    q.add_argument("note",help="external job label or billing evidence, no private URL")
    q=sub("ingest","verify and copy an original clip into the project")
    q.add_argument("take")
    q.add_argument("file")
    q.add_argument("--job")
    q.add_argument("--replace",action="store_true")
    story.add_commands(sub)
    q=sub("preflight","check the opening, visual payoff and dialogue before shooting")
    q.add_argument("--review",type=Path,metavar="FILE",help="filled copy of preflight-form.json")
    flow.add_commands(sub)
    series.add_commands(sub)
    publicity.add_commands(sub)
    realism.add_commands(sub)
    beats.add_commands(sub)
    formation.add_commands(sub)
    dailies.add_commands(sub)
    performance.add_commands(sub)
    def recordings(q):
        dialogue=q.add_mutually_exclusive_group()
        dialogue.add_argument("--speech",type=Path,metavar="DIR")
        dialogue.add_argument("--voice",type=Path)
        dialogue.add_argument("--voice-map",type=Path,metavar="FILE",
                              help="private JSON mapping speakers and/or spoken line numbers to local recordings")
        for role in ("room","foley","score"):
            q.add_argument("--"+role,type=Path)
        q.add_argument("--effects", type=Path, metavar="FILE", help="local action effects with shot IDs and reviewed events")
        q.add_argument("--score-db",type=float,default=-12)
        q.add_argument("--native-db",type=float)
    recordings(sub("conform","fit speech, effects, score or reviewed native audio to the edit"))
    q=sub("flow-finish","align audio, render watched footage, check both cuts and package the edit")
    q.add_argument("version")
    recordings(q)
    q.add_argument("--no-publicity",action="store_true",help="skip cover and post drafts")
    vocal = q.add_mutually_exclusive_group()
    vocal.add_argument("--wordless",action="store_true",help="omit all separate voice tracks in this mix")
    vocal.add_argument("--compare",action="store_true",help="also export the same clean picture with beds alone")
    captions=q.add_mutually_exclusive_group()
    captions.add_argument("--captioned",action="store_true",help="require burned captions")
    captions.add_argument("--sidecars",action="store_true",help="no burn-in")
    q.add_argument("--hd",action="store_true")
    q.add_argument("--cover",type=float)
    q.add_argument("--font",default="Noto Sans CJK SC")
    q=sub("cut","render an immutable master or an isolated preview")
    q.add_argument("version")
    q.add_argument("--preview",metavar="FIRST[:LAST]")
    q.add_argument("--hd",action="store_true",help="1920x1080 or 1080x1920 instead of 720p")
    q.add_argument("--mute",action="store_true",help="explicitly request a silent review")
    q.add_argument("--require-voice",action="store_true",help="fail if no audible voice track is scheduled")
    variants=q.add_mutually_exclusive_group()
    variants.add_argument("--wordless",action="store_true",help="skip voice tracks and retain the background")
    variants.add_argument("--compare",action="store_true",help="also export wordless.mp4 on the same picture")
    burn=q.add_mutually_exclusive_group()
    burn.add_argument("--burn",action="store_true",help="require subtitles in the selected range")
    burn.add_argument("--no-burn",dest="burn",action="store_false",help="write sidecars only")
    q.set_defaults(burn=None)
    q.add_argument("--font",default="Noto Sans CJK SC")
    q.add_argument("--cover",type=float,help="seconds relative to this export")
    q=sub("review","extract contact frames or record a real review")
    q.add_argument("version")
    q.add_argument("--at",type=float)
    q.add_argument("--line",type=int,help="1-based spoken line in the selected export")
    q.add_argument("--observed",choices=("matched","offscreen","closed","drift"))
    q.add_argument("--field",choices=("picture","listening","audience"))
    q.add_argument("--verdict",choices=("pass","revise"))
    q.add_argument("--note")
    target=q.add_mutually_exclusive_group()
    target.add_argument("--captioned",action="store_true")
    target.add_argument("--wordless",action="store_true",help="inspect the alternate mix")
    return p


def main():
    a=parser().parse_args()
    if a.cmd=="styles":
        base = "https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@main/media/"
        items = [dict(code=key, name=name, title=title, type="local film", seconds=seconds,
                      ratio="16:9", sample=base+video)
                 for key,name,title,seconds,video in (
                     ("A1","电影三维","最佳观影位",10,"a1-voice-zh.mp4"),
                     ("B2","彩色手绘","再存一颗",20,"b2-voice-zh.mp4"),
                     ("B4","像素剧场","第一只刹车的企鹅",20,"b4-zh.mp4"))]
        for k, v in looks.LOOKS.items():
            entry = dict(code=k, name=v["name"], type="Flow pilot", title=v["title"],
                         seconds=8, ratio=v["ratio"], sample=base+"looks/"+k.lower()+".mp4",
                         bundled="first frame + storyboard", planned_seconds=8,
                         frame=str(ROOT/"examples"/"looks"/f"{k}.jpg"))
            if k == "A2":
                entry["photography"] = {code: data["name"] for code, data in photography.PROFILES.items()}
            if v.get("short"):
                entry.update(sample=base+"duet/"+v["short"]+".mp4", seconds=16, planned_seconds=16,
                             bundled="two starting frames + storyboard", takes=2)
            if v.get("renderer"):
                entry.update(type="local animation", renderer=str(ROOT/v["renderer"]),
                             bundled="first frame + storyboard + silent renderer")
            items.append(entry)
        print(json.dumps(sorted(items,key=lambda item:item["code"]),ensure_ascii=False,indent=2))
        return
    if a.cmd=="doctor":
        print(json.dumps({name:shutil.which(name) for name in
                          ["ffmpeg","ffprobe","g++","pkg-config","fc-match"]},indent=2))
        for name in ["ffmpeg","ffprobe"]:
            need(shutil.which(name),f"install {name}")
        filters=run(["ffmpeg","-hide_banner","-filters"]).stdout
        print("ASS burn-in:", " ass " in filters)
        print("Speech ducking:", " sidechaincompress " in filters)
        print("Motion checks:", all(" "+x+" " in filters for x in ("scdet","freezedetect","metadata","tile")))
        print("Poster scoring:", " signalstats " in filters)
        if shutil.which("fc-match"):
            print("Caption font:",run(["fc-match","Noto Sans CJK SC"]).stdout.strip())
        return
    root=a.project.resolve()
    need(root!=ROOT and ROOT not in root.parents,"write episode files outside the installed skill")
    if a.cmd=="new":
        need(a.idea.strip() or a.template or a.style_pilot,"supply --idea, --template or --style-pilot")
        result=init(root,a)
    else:
        f=load(root/"film.json")
        if a.cmd in ("plan","adapt","flow","hold","flow-arm","frame-check","ingest") and (root/"direction-template.json").exists():
            need("director" in f, "restore director in film.json from direction-template.json")
        with lock(root):
            if a.cmd=="plan":
                result=plan(root,f)
            elif a.cmd=="adapt":
                result=director.adapt(root,f,a)
            elif a.cmd=="preflight":
                import preflight
                from project import validate
                result=preflight.assess(root,f,validate(f),review=a.review,write=True)
            elif a.cmd=="story":
                from project import validate
                result=story.assess(root,f,validate(f, outline=True),review=a.review,write=True)
            elif a.cmd=="cast-lock":
                result=series.cast_lock(root,f,a)
            elif a.cmd=="frame-check":
                result=realism.frame(root,f,a.take,a)
            elif a.cmd=="beats":
                result=beats.process(root,f,a)
            elif a.cmd=="formation":
                result=formation.process(root,f,a)
            elif a.cmd=="dailies":
                result=dailies.process(root,f,a)
            elif a.cmd=="follow":
                result=performance.follow(root,f,a)
            elif a.cmd=="publicity":
                result=publicity.build(root,f,a)
            elif a.cmd=="flow-finish":
                result=flow.finish(root,f,a)
            elif a.cmd=="flow" or a.cmd.startswith("flow-"):
                result=flow.process(root,f,a)
            elif a.cmd=="conform":
                from conform import conform
                result=conform(root,f,a)
            elif a.cmd=="cut":
                result=cut(root,f,a)
            elif a.cmd=="review":
                result=review(root,a)
            else:
                result=job(root,f,a)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,KeyError,TypeError,IndexError,AttributeError) as e:
        sys.exit("AVD: "+str(e))
