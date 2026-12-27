"""Frame-accurate shot assembly, optional sound and caption delivery, independent review."""
from pathlib import Path
import re
import captions
import dub
import mouths
import notices
import performance
import series
import speech
import tempfile
from project import (digest,dump,fingerprint,FORMATS,ident,load,local,need,now,number,
                     probe,run,validate,write)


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
        cmd += ["-af","silencedetect=noise=-75dB:d=0.30,volumedetect"]
        properties.update(seconds=dur,codec=audio["codec_name"])
    log = run(cmd+["-f","null","-"]).stderr
    for line in log.splitlines():
        if "black_start:" in line or "freeze_start:" in line or "freeze_duration:" in line:
            flags.append(line.split("] ")[-1])
        tail = re.search(r"silence_end: ([0-9.]+) .*silence_duration: ([0-9.]+)",line)
        if tail and abs(float(tail[1])-d)<.05:
            properties["quiet_end_seconds"]=float(tail[2])
            flags.append("quiet ending ("+tail[2]+"s). Listen for a lost effect or deliberate pause.")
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


def score_gate(gaps, start, end):
    """Apply the current edit's gaps in sample time, before delaying a partial stem."""
    factors = []
    for a, b in gaps:
        if b <= start or a >= end:
            continue
        if a <= start and b >= end:
            return "volume=0,"
        # Keep absolute timing across preview starts. Fade only the audible side
        # of each edge over 5 ms, so a sustained note does not click.
        left = round((a-start)*48000)
        right = round((b-start)*48000)
        factors.append(f"clip(max({left}-n,n-{right})/240,0,1)")
    if not factors:
        return ""
    gain = "*".join(factors)
    return f"aeval=exprs='val(0)*{gain}|val(1)*{gain}':channel_layout=stereo,aformat=channel_layouts=stereo,"


def cut(root, f, a):
    series.check(root,f)
    timeline = tl = validate(f)
    beat_plan = None
    gaps = []
    if (root/"beats.json").is_file():
        import beats
        beat_plan = beats.schedule(f,load(local(root,"beats.json")),tl)
        gaps = [(c["at"],c["end"]) for c in beat_plan["cues"] if c["role"]=="score_gap"]
    need(f["mode"]!="plan", "plan mode: set the authorized mode in film.json first")
    need(f["mode"]=="auto" or a.preview, "preview mode needs --preview FIRST:LAST")
    if a.preview:
        names=[s["id"] for s in tl]
        pair=a.preview.split(":")
        need(len(pair)<=2,"expected FIRST:LAST")
        tl=tl[names.index(pair[0]):names.index(pair[-1])+1]
        need(tl, "preview range reversed")
    l = load(root/"ledger.json")
    if not a.preview:
        performance.check_sync(root,f,l)
        from flow import issue_step
        for key in {s["take"] for s in tl}:
            if key in l["media"]:
                need(not issue_step(root,f,l,key), "unresolved visual review for "+key)
    import story
    scripted_voice=story.delivery(root,f,a)
    exclude_voice = getattr(a,"wordless",False) or speech.wants_beds(f)
    if f["sound"]=="mix" and not a.mute:
        from conform import check_conform
        check_conform(root,f,timeline,l,skip_voice=exclude_voice)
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
        picture=record.get("picture",record)
        path=local(root,picture["path"])
        if k not in checks:
            need(digest(path)==picture["sha256"],"source changed "+k)
            if "picture" in record:
                need(digest(local(root,record["path"]))==record["sha256"],"source changed "+k)
                checks[k+"/picture"]=picture["sha256"]
            checks[k]=record["sha256"]
        need(s["src"][1] <= record["seconds"]+.5/fps, "trim outside imported media")
        # Repeated inputs keep discontiguous trims independent. No input audio is mapped.
        sources.extend(["-protocol_whitelist","file,pipe","-i",path])
        method = "neighbor" if f["style"]=="B4" else "lanczos"
        crop = ""
        if "punch" in s:
            z,x,y=s["punch"]
            crop=f"crop=trunc(iw/{z}/2)*2:trunc(ih/{z}/2)*2:(iw-ow)*{x}:(ih-oh)*{y},"
        base = (f'[{i}:v:0]setpts=PTS-STARTPTS,trim=start={s["src"][0]},'
                f'setpts=PTS-STARTPTS,fps={fps},trim=end_frame={s["frames"]},')
        if s.get("inserts"):
            performance.insert_filters(filters,base,s,i,w,h,method,fps)
        else:
            filters.append(base+f'{crop}scale={w}:{h}:flags={method},setsar=1,format=yuv420p,setpts=N/({fps}*TB)[v{i}]')
        video.append(f"[v{i}]")
    layer = notices.ass(f,start,end)
    overlay = ",ass=notices.ass" if layer else ""
    filters.append("".join(video)+f"concat=n={len(tl)}:v=1:a=0,settb=1/{fps},setpts=N{overlay}[outv]")
    sound = f["sound"]=="mix" and not a.mute
    tracks=[]
    voices=[]
    compare = getattr(a,"compare",False)
    must_speak=getattr(a,"require_voice",False) or compare or scripted_voice
    need(not (exclude_voice and must_speak), "wordless conflicts with required voice or comparison")
    need(sound or not must_speak,"voice needs a non-muted mix")
    lines = []
    if sound:
        active = [t for t in f["tracks"] if not (exclude_voice and t["role"]=="voice")]
        for j,(tr,y,z,skip) in enumerate(segment(active,start,end,"at")):
            p=local(root,tr["file"])
            _,length=probe(p,"audio")
            offset=tr.get("in",0)+skip
            need(length+.025>=offset+z-y,"short audio file "+p.name)
            checks[tr["file"]]=digest(p)
            sources.extend(["-protocol_whitelist","file,pipe","-i",p])
            gate = score_gate(gaps,start+y,start+z) if tr["role"]=="score" else ""
            filters.append(f'[{j+len(tl)}:a:0]atrim=start={offset:.8f}:duration={z-y:.8f},'
                           f'asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,'
                           f'{gate}volume={float(tr.get("db",0))}dB,adelay={round(y*48000)}S:all=1[a{j}]')
            (voices if tr["role"]=="voice" else tracks).append(f"[a{j}]")
            if must_speak and tr["role"]=="voice":
                log=run(["ffmpeg","-hide_banner","-nostats","-protocol_whitelist","file,pipe",
                         "-ss",str(offset),"-t",str(z-y),"-i",p,"-vn","-af",
                         f'volume={float(tr.get("db",0))}dB,volumedetect',"-f","null","-"]).stderr
                peak=re.search(r"max_volume: ([-.0-9]+) dB",log)
                need(peak and float(peak[1])>-65,"silent or near-silent voice track")
        need(voices or not must_speak,"no voice track scheduled in this interval")
        need(voices or tracks, "mix requested without tracks in range. Supply tracks or explicitly request a silent review.")
        if voices:
            lines = mouths.review_lines(f,timeline,start,end)
        if compare:
            need(tracks, "comparison needs room, effects or score in this interval")
            # Split the aligned beds before ducking. The two cuts share every picture packet.
            bed = dub.bus(filters,tracks,"aligned",duration)
            filters.append(bed+"asplit=2[withspeech][plain]")
            filters.append("[plain]alimiter=limit=0.86:level=false:latency=true,"
                           f"apad,atrim=duration={duration:.8f}[alternate]")
            tracks=["[withspeech]"]
        dub.mix(filters,voices,tracks,duration)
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
        if layer:
            write(d/"notices.ass",layer)
        extra = ["-map","[alternate]","-c:a","aac","-b:a","192k","-map_metadata","-1",d/"bed.m4a"] if compare else []
        run(cmd+settings+[mp4]+extra,cwd=d)
        report=inspect(mp4,fps,frames,sound)
        report.update(source_checks=checks,voice_tracks=len(voices),ducking=bool(voices and tracks),generated=now(),kind="preview" if a.preview else "master",
                      muted_for_review=bool(a.mute),range=[start,end])
        report["speech_mode"] = ("silent" if not sound else "wordless" if not voices
                                 else speech.treatment(f)[0])
        if compare:
            alternate=d/"wordless.mp4"
            run(["ffmpeg","-v","error","-xerror","-n","-i",mp4,"-i",d/"bed.m4a",
                 "-map","0:v:0","-map","1:a:0","-c","copy","-movflags","+faststart",
                 "-map_metadata","-1",alternate])
            (d/"bed.m4a").unlink()
            report["wordless"]=inspect(alternate,fps,frames,True)
            report["wordless"].update(voice_tracks=0,ducking=False,speech_mode="wordless")
        caps=[dict(cap,start=y,end=z) for cap,y,z,_ in segment(f["captions"],start,end,"start")
              if round(y*100)<round(z*100)]
        if f.get("subtitles") is False:
            caps=[]
        if caps and a.burn is not False:
            sub=captions.render(mp4,d,caps,f["style"],a.font)
            report["captioned"]=inspect(sub,fps,frames,sound)
        elif caps:
            caps=captions.clean(caps,duration)
            write(d/"captions.srt",captions.srt(caps))
            write(d/"captions.ass",captions.ass(caps,f["style"],w,h,a.font))
        elif a.burn:
            raise ValueError("no captions to burn")
        timing = duration*.35 if a.cover is None else number(a.cover)
        need(timing<duration,"cover out of bounds")
        run(["ffmpeg","-loglevel","error","-ss",f"{min(timing,duration-1/fps):.6f}","-i",mp4,
             "-frames:v","1","-q:v","2",d/"cover.jpg"])
        rate=min(fps,12/duration)
        run(["ffmpeg","-loglevel","error","-i",mp4,"-vf",
             f"fps={rate:.9f}:round=up,scale=320:-2,tile=4x3:padding=3:margin=2:color=0x17232c",
             "-frames:v","1","-q:v","2",d/"contact.jpg"])
        if beat_plan:
            dump(d/"beat-plan.json",beat_plan)
            report["beats"] = dict(state=beat_plan["state"], issues=beat_plan["issues"],
                                   score_gaps=gaps, timebase="full edit seconds")
            report["warnings"].extend(beat_plan["issues"])
        if lines:
            report["mouths"] = lines
            if "captioned" in report:
                report["captioned"]["mouths"] = [dict(row) for row in lines]
        dump(d/"review.json",report)
        dump(d/"film.json",f)
        dump(d/"edit.json",tl)
        # Publish only after every file has decoded. Never replace a prior export.
        d.rename(outdir)
    result=dict(path=str(outdir/mp4.name),frames=frames,seconds=duration,warnings=report["warnings"])
    if lines:
        result["mouths"] = lines
    if layer:
        result["notices"]=str(outdir/"notices.ass")
    if caps:
        result.update(srt=str(outdir/"captions.srt"),ass=str(outdir/"captions.ass"))
    if compare:
        result.update(wordless=str(outdir/"wordless.mp4"), wordless_warnings=report["wordless"]["warnings"])
    if "captioned" in report:
        result.update(captioned=str(outdir/"captioned.mp4"),
                      caption_warnings=report["captioned"]["warnings"])
    return result


def review(root,a):
    d=local(root,"exports/"+ident(a.version))
    data=load(d/"review.json")
    name = "captioned" if a.captioned else "wordless" if a.wordless else None
    need(not name or name in data, "this version has no "+str(name)+" alternate")
    r=data[name] if name else data
    src=local(d,r["file"])
    need(digest(src)==r["sha256"], "export changed, review its new version")
    line, observed = getattr(a,"line",None), getattr(a,"observed",None)
    if line is not None or observed is not None:
        need(line is not None and not a.field and a.at is None,
             "use --line and --observed together, separately from --field or --at")
        consistent = mouths.review_line(r,line,observed,a.verdict,a.note)
        dump(d/"review.json",data)
        need(consistent, "mouth observation conflicts with plan, recorded revise for line and picture")
        return r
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
        if a.field == "picture" and a.verdict == "pass":
            mouths.require_review(r)
        r[a.field]=a.verdict
        r.setdefault("notes",[]).append([now(),a.field,a.verdict,a.note])
        dump(d/"review.json",data)
    return r
