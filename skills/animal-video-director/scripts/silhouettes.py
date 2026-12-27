"""Flag extra high-contrast shapes for inspection. No animal or identity classifier."""
import subprocess
from project import need


def components(gray, width, bounds, dark, level, minimum):
    """8-connected thresholded areas fully evaluated in the requested search window."""
    left, top, right, bottom = bounds
    stride = right - left + 2
    mask = bytearray(stride * (bottom - top + 2))
    lut = bytes(int(c < level if dark else c > level) for c in range(256))
    for y in range(top, bottom):
        dst = (y-top+1)*stride+1
        mask[dst:dst+right-left] = gray[y*width+left:y*width+right].translate(lut)
    offsets = (-stride-1, -stride, -stride+1, -1, 1, stride-1, stride, stride+1)
    count = 0
    index = mask.find(b'\x01')
    while index >= 0:
        stack = [index]
        mask[index] = 0
        size = 0
        while stack:
            pos = stack.pop()
            size += 1
            for offset in offsets:
                j = pos+offset
                if mask[j]:
                    mask[j] = 0
                    stack.append(j)
        count += size >= minimum
        index = mask.find(b'\x01', index+1)
    return count


def scan(path, times, config):
    """One decoded frame at a time. Require several consecutive detections."""
    need(isinstance(config,dict) and set(config)=={"box","contrast","level","min_area","max_count","min_frames"},
         "supply box, contrast, level, min_area, max_count, min_frames")
    mode = config["contrast"]
    need(mode in ("dark","bright"), "choose dark or bright")
    level, minimum, expected, persistence = (config[k] for k in ("level","min_area","max_count","min_frames"))
    need(all(type(i) is int for i in (level, minimum, expected, persistence)) and
         0 < level < 255 and minimum > 0 and expected >= 0 and persistence > 0, "invalid silhouette thresholds")
    box = config["box"]
    need(isinstance(box,list) and len(box)==4 and all(type(v) in (float,int) and 0 <= v <= 1 for v in box),
         "box expects normalized left, top, right, bottom")
    w,h = 320,180
    bounds = [round(v*d) for v,d in zip(box,(w,h,w,h))]
    x,y,r,b = bounds
    need(x < r and y < b and (r-x)*(b-y) >= minimum, "empty or undersized silhouette window")
    cmd = ["ffmpeg","-nostdin","-v","error","-xerror","-threads","2","-filter_threads","1",
           "-protocol_whitelist","file,pipe","-i",str(path),"-map","0:v:0","-an",
           "-vf",f"scale={w}:{h}:flags=area,format=gray","-vsync","0","-f","rawvideo","pipe:1"]
    runs, first, peak = [], 0, 0
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL) as p:
        try:
            for i in range(len(times)):
                frame = p.stdout.read(w*h)
                if i == len(times)-1:
                    need(not frame,"extra decoded frames, inspect timing")
                    count = 0
                else:
                    need(len(frame)==w*h,"missing decoded frames, inspect timing")
                    count = components(frame,w,bounds,mode=="dark",level,minimum)
                if count > expected:
                    peak = max(count,peak)
                    continue
                if i-first >= persistence:
                    runs.append(dict(frames=[first,i],src=[round(times[first],6),round(times[i],6)],
                                     peak=peak,inspect=(first+i-1)//2))
                first,peak = i+1,0
            need(p.wait()==0,"silhouette decode failed")
        finally:
            if p.poll() is None:
                p.kill()
    return dict(grid=[w,h],bounds=bounds,alerts=runs,config=config,
                note="只标出连续多帧超过上限的明暗轮廓。逐一核对影子、遮挡与真实角色。")
