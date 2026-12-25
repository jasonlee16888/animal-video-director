"""Frame-accurate shot assembly, optional sound and caption delivery, independent review."""
from pathlib import Path
import re
import math
import tempfile
import shutil
from project import (digest,dump,fingerprint,FORMATS,ident,load,local,need,now,number,
                     probe,run,validate,write)


def stamp(sec):
    s,ms = divmod(round(sec*1000),1000)
    m,s = divmod(s,60)
    h,m = divmod(m,60)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def segment(seq, a, b, key):
    for item in seq:
        start = item[key]
        end = item["end"] if key=="start" else start+item["seconds"]
        if start < b and end > a:
            yield item,max(start,a)-a,min(end,b)-a,max(start,a)-start


def inspect(path, fps, frames, sound):
    video,d = probe(path,"video")
    need(video.get("codec_name")=="h264" and video["pix_fmt"]=="yuv420p","unexpected video codec")
    flags = []
    need(abs(d-frames/fps)<.51/fps and int(video["nb_frames"])==frames,
         f"frame count mismatch {d}s {video.get('nb_frames')} frames, expected {frames} at {fps}fps")
    cmd = ["ffmpeg","-hide_banner","-nostats","-xerror","-i",path,
           "-vf","blackdetect=d=0.12:pix_th=0.045,freezedetect=n=-54dB:d=0.65"]
    properties = {}
    if sound:
        audio,dur = probe(path,"audio")
        need(abs(dur-d)<.12,"audio duration drift")
        cmd += ["-af","volumedetect"]
        properties.update(seconds=dur,codec=audio["codec_name"])
    log = run(cmd+["-f","null","-"]).stderr
    for line in log.splitlines():
        if "black_start:" in line or "freeze_start:" in line or "freeze_duration:" in line:
            flags.append(line.split("] ")[-1])
        m = re.search(r"(max|mean)_volume: ([-.0-9]+) dB",line)
        if m:
            properties[m[1]+"_dbfs"]=float(m[2])
    if sound:
        if properties.get("max_dbfs",0)>=-.1:
            flags.append("hot peak: listen for clipping")
        need(properties.get("max_dbfs",-100)>-80,"mixed track is silent")
    return dict(decoded=True,file=path.name,sha256=digest(path),frames=frames,seconds=d,
                width=video["width"],height=video["height"],fps=fps,audio=properties,
                warnings=flags,picture="unchecked",listening="unchecked" if sound else "silent",
                audience="unchecked")


def cut(root, f, a):
    tl = validate(f)
    need(f["mode"]!="plan", "plan mode: set the authorized mode in film.json first")
    need(f["mode"]=="auto" or a.preview, "preview mode needs --preview FIRST:LAST")
    if a.preview:
        names=[s["id"] for s in tl]
        pair=a.preview.split(":")
        need(len(pair)<=2,"expected FIRST:LAST")
        tl=tl[names.index(pair[0]):names.index(pair[-1])+1]
        need(tl, "preview range reversed")
    l = load(root/"ledger.json")
    fps = f["fps"]
    w,h=FORMATS[f["ratio"]]
    if a.hd:
        w,h=w*3//2,h*3//2
    start, end = tl[0]["start"], tl[-1]["end"]
    frames = sum(s["frames"] for s in tl)
    duration = frames/fps
    outdir=local(root,"exports/"+ident(a.version))
    need(not outdir.exists(), "choose a fresh version name")
    sources = []
    filters = []
    video = []
    checks = {}
    for i,s in enumerate(tl):
        k=s["take"]
        need(k in l["media"],"missing source "+k)
        record=l["media"][k]
        need(record["plan"]==fingerprint(f,k), f"{k} production notes changed, inspect and re-ingest")
        path=local(root,record["path"])
        if k not in checks:
            need(digest(path)==record["sha256"],"source changed "+k)
            checks[k]=record["sha256"]
        need(s["src"][1] <= record["seconds"]+.5/fps, "trim outside imported media")
        # Repeated inputs keep discontiguous trims independent. No input audio is mapped.
        sources.extend(["-protocol_whitelist","file,pipe","-i",path])
        method = "neighbor" if f["style"]=="B4" else "lanczos"
        filters.append(f'[{i}:v:0]setpts=PTS-STARTPTS,trim=start={s["src"][0]},'
                       f'setpts=PTS-STARTPTS,fps={fps},trim=end_frame={s["frames"]},'
                       f'scale={w}:{h}:flags={method},setsar=1,format=yuv420p,setpts=N/({fps}*TB)[v{i}]')
        video.append(f"[v{i}]")
    filters.append("".join(video)+f"concat=n={len(tl)}:v=1:a=0,settb=1/{fps},setpts=N[outv]")
    sound = f["sound"]=="mix" and not a.mute
    tracks=[]
    if sound:
        for j,(tr,y,z,skip) in enumerate(segment(f["tracks"],start,end,"at")):
            p=local(root,tr["file"])
            _,length=probe(p,"audio")
            offset=tr.get("in",0)+skip
            need(length+.025>=offset+z-y,"short audio file "+p.name)
            checks[tr["file"]]=digest(p)
            sources.extend(["-protocol_whitelist","file,pipe","-i",p])
            filters.append(f'[{j+len(tl)}:a:0]atrim=start={offset:.8f}:duration={z-y:.8f},'
                           f'asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,'
                           f'volume={float(tr.get("db",0))}dB,adelay={round(y*48000)}S:all=1[a{j}]')
            tracks.append(f"[a{j}]")
        need(tracks, "mix requested without tracks in range. Supply tracks or explicitly request a silent review.")
        filters.append("".join(tracks)+f"amix=inputs={len(tracks)}:normalize=0:duration=longest,"
                       f"alimiter=limit=0.88:level=false:latency=true,apad,atrim=duration={duration:.8f}[outa]")
    cmd=["ffmpeg","-y","-loglevel","error","-xerror","-filter_complex_threads","2",*sources,
         "-filter_complex",";".join(filters),"-map","[outv]"]
    if sound:
        cmd+=["-map","[outa]","-c:a","aac","-b:a","192k"]
    else:
        cmd+=["-an"]
    settings=["-r",str(fps),"-fps_mode","cfr","-c:v","libx264","-pix_fmt","yuv420p","-crf","16","-threads","3",
              "-preset","fast","-movflags","+faststart","-map_metadata","-1"]
    outdir.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=outdir.parent) as work:
        d=Path(work)
        mp4=d/("preview.mp4" if a.preview else "clean.mp4")
        run(cmd+settings+[mp4])
        report=inspect(mp4,fps,frames,sound)
        report.update(source_checks=checks,generated=now(),kind="preview" if a.preview else "master",
                      muted_for_review=bool(a.mute),range=[start,end])
        caps=[]
        for j,(cap,y,z,_) in enumerate(segment(f["captions"],start,end,"start"),1):
            caps.append(f'{j}\n{stamp(y)} --> {stamp(z)}\n{cap["text"]}\n\n')
        if caps:
            write(d/"captions.srt","".join(caps))
        if a.burn:
            need(caps,"no captions to burn")
            need(re.fullmatch(r"[A-Za-z0-9 _-]+",a.font),"use a plain family name")
            sub=d/"captioned.mp4"
            font_size = 13 if h>w else 16
            run(["ffmpeg","-loglevel","error","-xerror","-i",mp4,"-vf",
                 "subtitles=captions.srt:force_style='FontName="+a.font+
                 f",FontSize={font_size},MarginV=28,Outline=1,Shadow=0'", "-c:a","copy",*settings,sub],cwd=d)
            report["captioned"]=inspect(sub,fps,frames,sound)
        timing = duration*.35 if a.cover is None else number(a.cover)
        need(timing<duration,"cover out of bounds")
        run(["ffmpeg","-loglevel","error","-ss",f"{min(timing,duration-1/fps):.6f}","-i",mp4,
             "-frames:v","1","-q:v","2",d/"cover.jpg"])
        rate=min(fps,12/duration)
        run(["ffmpeg","-loglevel","error","-i",mp4,"-vf",
             f"fps={rate:.9f}:round=up,scale=320:-2,tile=4x3:padding=3:margin=2:color=0x17232c",
             "-frames:v","1","-q:v","2",d/"contact.jpg"])
        dump(d/"review.json",report)
        dump(d/"film.json",f)
        dump(d/"edit.json",tl)
        # Publish only after every file has decoded. Never replace a prior export.
        d.rename(outdir)
    return dict(path=str(outdir/mp4.name),frames=frames,seconds=duration,warnings=report["warnings"])


def review(root,a):
    d=local(root,"exports/"+ident(a.version))
    data=load(d/"review.json")
    r=data["captioned"] if a.captioned else data
    src=local(d,r["file"])
    need(digest(src)==r["sha256"], "export changed, review its new version")
    if a.at is not None:
        at=number(a.at)
        need(at<r["seconds"],"outside result")
        for i in (-2,-1,0,1,2):
            frame=max(0,min(round(at*r["fps"])+i,r["frames"]-1))
            dest=d/(src.stem+f"-f{frame:05}.png")
            run(["ffmpeg","-loglevel","error","-y","-i",src,"-vf",f"select=eq(n\\,{frame})",
                 "-frames:v","1",dest])
    if a.field:
        need(a.verdict and a.note and a.note.strip(),"verdict and evidence needed")
        need(r[a.field]!="silent","silent video")
        r[a.field]=a.verdict
        r.setdefault("notes",[]).append([now(),a.field,a.verdict,a.note])
        dump(d/"review.json",data)
    return r
