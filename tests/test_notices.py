"""Offline tests for message timing, protected text and FFmpeg overlays on edited footage."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cli", type=Path, default=REPO/"skills/animal-video-director/scripts/avd.py")
    sys.path.insert(0, str(parser.parse_args().cli.resolve().parent))
    sys.dont_write_bytecode = True
    import notices

    card = dict(start=1.79,end=3.93,sender="老板",clock="17:59")
    first = dict(card,start=4.27,end=7.70,text="帮我跑一下这份数据")
    last = dict(card,start=17.27,end=21.72,clock="18:00",text="刚才文件发错了。",
                reply="再跑一遍。",reply_at=19.06)
    film = dict(ratio="9:16", notices=[card,first,last])
    notices.validate(film,24)
    assert notices.ass({},0,1) == ""
    assert notices.ass(film,3.93,4.27) == ""
    assert notices.ass(film,7.7,17.27) == ""
    assert notices.ass(film,21.72,24) == ""
    online = notices.ass(film,0,4.27)
    assert "已上线" in online and first["text"] not in online
    assert "再跑一遍" not in notices.ass(film,16,19.06)
    assert "帮我跑" not in notices.ass(film,16,24)
    partial = notices.ass(film,19.5,20.5)
    assert last["reply"] in partial and "18:00" in partial and "17:59" not in partial
    assert all(",0:00:00.00,0:00:01.00," in line and r"\move" not in line
               for line in partial.splitlines() if line.startswith("Dialogue: "))
    assert r"\move" in notices.ass(film,1.81,1.95)
    assert r"\fade" in notices.ass(film,3.84,3.93)
    alt = dict(film, notices=[dict(last,sender="新来的摄影师",avatar="initial")])
    assert "新来的摄影师" in notices.ass(alt,16,24)
    assert "老板" not in notices.ass(alt,16,24)

    cases = [dict(film,ratio="16:9"),dict(film,notices=[card,card]),dict(film,notices={})]
    for change in [dict(start=1.3),dict(start=float("nan")),dict(end=25),dict(text=""),
                   dict(sender="头像名字不能太长"),dict(end=17.6),dict(reply_at=17.4),
                   dict(reply_at=21.3),dict(sender=r"{\p1}"),dict(text=r"\nboom"),
                   dict(reply="stop\nDialogue: 0"),dict(clock="24:00"),dict(clock="13:66"),
                   dict(avatar="file"),dict(url="secret"),dict(text="超过十一字的消息一定会被拒绝")]:
        cases.append(dict(film,notices=[first,dict(last,**change)]))
    cases.extend(dict(film,notices=[dict(card,**q)]) for q in
                 [dict(reply="hi"),dict(reply_at=2.7),dict(reply="hi",reply_at=2.5)])
    for bad in cases:
        try:
            notices.validate(bad,24)
        except ValueError:
            continue
        raise AssertionError(bad)

    with tempfile.TemporaryDirectory() as td:
        # Compare decoded frame checksums. The full film and trimmed preview must
        # show matching card states at both ends of the reveal.
        def hashes(t,u):
            src = f"color=c=0x736449:size=360x640:rate=4:duration={u-t}"
            track = Path(td)/"notices.ass"
            track.write_text(notices.ass(film,t,u),encoding="utf-8")
            result = subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",src,
                                     "-vf","ass=notices.ass","-threads","1","-f","framemd5","-"],
                                    text=True,capture_output=True,cwd=td,check=True)
            return [s.split(",")[-1] for s in result.stdout.splitlines() if s and s[0] != "#"]
        frames = hashes(0,24)
        clip = hashes(18,21)
        assert len(set(frames[i*4] for i in [0,3,5,18,20])) == 5
        assert frames[0] == frames[4*10] == frames[4*23]
        assert frames[4*18] == clip[0] and frames[4*20] == clip[8]
        assert frames[4*18] != frames[4*20]
    print("PASS: portrait notices, timing, trimmed previews, reply reveal, safe values and FFmpeg")


if __name__ == "__main__":
    main()
