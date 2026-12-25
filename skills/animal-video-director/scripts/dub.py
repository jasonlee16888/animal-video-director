#!/usr/bin/env python3
"""Mix recorded speech into a finished MP4 without re-encoding picture. No network or synthesis."""
import argparse

import sys
import tempfile
from pathlib import Path
sys.dont_write_bytecode=True
from project import ROOT, need, number, probe, run, dump, digest, write
import captions

DEMOS={"A1":10, "B2":20}


def bus(filters, labels, name, seconds):
    joined="".join(labels)
    op=f"amix=inputs={len(labels)}:normalize=0:duration=longest," if len(labels)>1 else ""
    trim = "" if seconds is None else f",atrim=duration={seconds:.8f}"
    filters.append(f"{joined}{op}apad{trim}[{name}]")
    return f"[{name}]"


def mix(filters, voices, beds, seconds):
    # Keep the full voice. Duck only the bed, with a slow enough recovery for syllable gaps.
    need(voices or beds, "no audio to mix")
    if voices and beds:
        # An EOF on either sidechain input can discard queued frames on the
        # other branch. Keep both padded. Bound the sum before the limiter.
        voice=bus(filters,voices,"speech",None)
        bed=bus(filters,beds,"bed",None)
        filters.append(voice+"asplit=2[narr][control]")
        filters.append(bed+"[control]sidechaincompress=threshold=0.055:ratio=3:attack=12:"
                       "release=290:link=average:detection=rms[under]")
        inputs=["[narr]","[under]"]
    else:
        inputs=voices or beds
    total=bus(filters,inputs,"sumtracks",seconds)
    filters.append(total+"alimiter=limit=0.86:level=false:latency=true,"
                   f"apad,atrim=duration={seconds:.8f}[outa]")


def tracks(a, seconds):
    if a.lines:
        need(a.srt and a.at==0,"--lines needs --srt and uses its own cue times")
        cues=captions.clean(captions.read_srt(a.srt),seconds)
        for j,c in enumerate(cues):
            audio=a.lines/f"{j+1:03}.wav"
            _,duration=probe(audio,"audio")
            stop=c["start"]+duration
            next_in=cues[j+1]["start"] if j+1<len(cues) else seconds
            need(stop<=next_in+.001,f"{audio.name} overlaps next cue or end. Revise the performance or move the cut.")
            yield audio,c["start"],duration,dict(c,end=stop)
    else:
        need(a.srt is None,"use --srt only with --lines")
        audio=a.voice
        if a.example:
            need(abs(seconds-DEMOS[a.example])<.05 and a.at==0,"use the exact example edit at offset zero")
            audio=ROOT/"examples"/a.example.lower()/"voice-zh.m4a"
        _,duration=probe(audio,"audio")
        need(number(a.at)<seconds and a.at+duration<=seconds+.050001,"voice exceeds film by over 50 ms")
        yield audio,a.at,duration,None


def dub(a):
    source=a.source.resolve()
    target=a.output.resolve()
    need(target!=ROOT and ROOT not in target.parents and not target.exists(),"choose a new external folder")
    for db in [a.voice_db,a.bed_db]:
        need(-60<=db<=18,"gain must be between -60 dB and +18 dB")
    before,seconds=probe(source,"video")
    need(before.get("codec_name")=="h264","use an H.264 MP4 source")
    def inp(p):
        return ["-protocol_whitelist","file,pipe","-i",p.resolve()]
    inputs=inp(source)
    has_bed=bool(run(["ffprobe","-v","error","-protocol_whitelist","file,pipe","-select_streams","a:0",
                      "-show_entries","stream=index","-of","csv=p=0",source]).stdout.strip())
    labels,voices,beds,aligned,stems=[],[],[],[],[]
    fmt="asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
    if has_bed and not a.replace_audio:
        labels.append(f"[0:a:0]{fmt},volume={a.bed_db}dB[original]")
        beds.append("[original]")
    for i,(p,start,length,cap) in enumerate(tracks(a,seconds),1):
        inputs+=inp(p)
        labels.append(f"[{i}:a:0]{fmt},volume={a.voice_db}dB,adelay={round(start*48000)}S:all=1[d{i}]")
        voices.append(f"[d{i}]")
        if cap:
            aligned.append(cap)
        stems.append(dict(file=p.name,at=start,seconds=length,sha256=digest(p)))
    mix(labels,voices,beds,seconds)
    target.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        d=Path(tmp)
        out=d/"dubbed.mp4"
        run(["ffmpeg","-nostdin","-xerror","-loglevel","error","-n",*inputs,
             "-filter_complex_threads","2","-filter_complex",";".join(labels),
             "-map","0:v:0","-map","[outa]","-c:v","copy","-c:a","aac","-b:a","192k",
             "-movflags","+faststart","-map_metadata","-1",out])
        v,vs=probe(out,"video")
        _,ats=probe(out,"audio")
        need(abs(vs-seconds)<.05 and abs(ats-seconds)<.05 and
             (not before.get("nb_frames") or before["nb_frames"]==v.get("nb_frames")),"duration or frame count changed")
        run(["ffmpeg","-v","error","-xerror","-i",out,"-f","null","-"])
        if aligned:
            write(d/"captions.srt",captions.srt(captions.clean(aligned,seconds)))
        dump(d/"mix.json",dict(source=source.name,voices=stems,voice_db=a.voice_db,bed_db=a.bed_db,
                              ducking=bool(beds),seconds=seconds,sha256=digest(out),listening="unchecked"))
        d.rename(target)
    return str(target/"dubbed.mp4")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path,help="H.264 MP4, preferably a voice-free mix")
    p.add_argument("output",type=Path,help="fresh output folder")
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--voice",type=Path,help="one aligned dry speech stem")
    g.add_argument("--example",choices=DEMOS,help="only for the matching original sample film")
    g.add_argument("--lines",type=Path,help="numbered recordings 001.wav, 002.wav, etc.")
    p.add_argument("--srt",type=Path,help="cue starts for --lines")
    p.add_argument("--at",type=float,default=0,help="time in seconds for --voice")
    p.add_argument("--voice-db",type=float,default=0)
    p.add_argument("--bed-db",type=float,default=0)
    p.add_argument("--replace-audio",action="store_true",help="drop the source track, e.g. if already voiced")
    print(dub(p.parse_args()))


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,KeyError,TypeError,IndexError,AttributeError) as err:
        sys.exit("Dubbing: "+str(err))
