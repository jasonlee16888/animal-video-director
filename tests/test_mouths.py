"""Offline checks of shot clock, cue windows and dialogue prompt routing."""
import argparse
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def review_exports(cli, root, f):
    """Exercise real render/review paths with a test pattern. Verdicts are test data only."""
    import project
    import mouths

    def call(command, *args, failure=None):
        run = subprocess.run([sys.executable, "-B", cli, command, root, *args],
                             text=True, capture_output=True, timeout=90)
        if failure:
            assert run.returncode and failure in run.stderr, (args, run.stderr)
            return
        assert not run.returncode, (args, run.stderr)
        return json.loads(run.stdout)

    source = root/"test.mp4"
    clips = project.ROOT/"examples/a1"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=160x90:r=24:d=8",
                    "-i", clips/"room.m4a", "-c:v", "libx264", "-c:a", "aac", "-t", "8", source], check=True)
    f.update(mode="preview", speech="mixed")
    native = dict(f["captions"][-1], kind="dialogue")
    off = dict(native, start=2, end=3, mouth=dict(route="offscreen", evidence="只拍听者，海獭的嘴始终在画外。"))
    f["captions"] = [dict(start=0, end=.8, text="天亮了", speaker="N", kind="narration"),
                     off, dict(off, start=3.6, end=4.1), native]
    for role, name in (("voice", "voice-zh.m4a"), ("room", "room.m4a")):
        shutil.copyfile(clips/name, root/name)
        f["tracks"].append(dict(role=role, at=0, seconds=8, file=name))
    project.dump(root/"film.json", f)
    media = {k: dict(path=source.name, seconds=8, plan=project.fingerprint(f, k),
                     sha256=project.digest(source)) for k in f["takes"]}
    project.dump(root/"ledger.json", dict(media=media))
    call("conform", "--native-db", "-12", failure="--native-db")
    assert project.load(root/"film.json") == f
    out = call("cut", "demo", "--preview", "S01", "--compare", "--burn")
    rows = out["mouths"]
    assert [(r["line"], r["route"], r["start"], r["end"], r["clipped"]) for r in rows] == [
        (3, "offscreen", 0, .1, True), (4, "native", .2, 1.6, False)]
    legacy = copy.deepcopy(f)
    for cue in legacy["captions"]:
        cue.pop("mouth", None)
    assert not mouths.review_lines(legacy, project.validate(legacy), 4, 8)
    assert "mouths" not in call("cut", "quiet", "--preview", "S01", "--mute", "--no-burn")
    assert "mouths" not in call("review", "demo", "--wordless")
    call("review", "demo", "--wordless", "--line", "4", failure="no such dialogue")
    call("review", "demo", "--line", "2", failure="no such dialogue")
    assert call("review", "demo", "--at", ".4")["mouths"] == rows
    picture = ("--field", "picture", "--verdict", "pass", "--note", "Test fixture")
    call("review", "demo", *picture, failure="3, 4")
    line3 = ("--line", "3", "--observed", "offscreen", "--verdict", "pass", "--note", "Test fixture")
    line4 = ("--line", "4", "--observed", "matched", "--verdict", "pass", "--note", "Test fixture")
    call("review", "demo", *line3[:-2], failure="evidence")
    call("review", "demo", *line3)
    call("review", "demo", *picture, failure="--line before passing picture: 4")
    call("review", "demo", *line4)
    assert call("review", "demo", *picture)["picture"] == "pass"
    call("review", "demo", "--captioned", *picture, failure="3, 4")
    call("review", "demo", "--line", "4", "--observed", "closed", "--verdict", "pass",
         "--note", "Test fixture", failure="recorded revise")
    assert call("review", "demo")["picture"] == "revise"
    assert call("review", "demo", *line4)["picture"] == "revise"
    call("review", "demo", *picture)
    bad = call("review", "demo", "--line", "4", "--observed", "drift",
               "--verdict", "revise", "--note", "Test fixture")
    assert bad["picture"] == "revise" and bad["mouths"][1]["verdict"] == "revise"
    call("review", "demo", "--line", "3", "--observed", "matched", "--verdict", "pass",
         "--note", "Test fixture", failure="recorded revise")
    with Path(out["captioned"]).open("ab") as altered:
        altered.write(b"changed")
    call("review", "demo", "--captioned", *line3, failure="export changed")
    assert call("review", "demo")["picture"] == "revise"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cli', type=Path, default=Path(__file__).resolve().parents[1] /
                    "skills/animal-video-director/scripts/avd.py")
    cli = ap.parse_args().cli.resolve()
    sys.path.insert(0, str(cli.parent))
    import director
    import mouths
    import project

    def audit(f):
        return mouths.inspect(f, project.validate(f))

    f = project.load(project.ROOT/'references/director.json')
    old = director.take_prompt(f, 'C01')
    assert not mouths.enabled(f) and audit(f)[0] == []
    f['speech'] = 'dialogue'
    assert len(audit(f)[0]) == 2 and director.take_prompt(f, 'C01') == old
    s, second = f['shots']
    s['src'] = [2, 7]
    s['edit_src'] = [3, 7]
    s['direction']['beats'] = [[0, 2, '抬头露出嘴，前爪悬在海带上。'], [2, 5, '左掌重重地拍在海带上，掀起涟漪。']]
    s['direction']['expression'] = '唇形跟着台词变化，两只耳朵贴在脸颊旁边。'
    f['takes']['C01'].update(opening='海獭在海水中漂浮，双眼望向岸边。', native_ambience='海水拍打礁石')
    second['edit_src'] = [0, 4]
    f['shots'].reverse()
    cue = dict(speaker='O', start=4.2, end=5.6, text='等我一下。',
               mouth=dict(route='native', window=[4.2, 5.6], evidence='面向岸边说话，稍停后张嘴。'))
    f['captions'] = [dict(start=0, end=.8, text='天亮了', spoken=False), cue]
    assert audit(f)[0]  # inherited closed-mouth direction
    f['director']['sound'] = '海浪拍岸，水声和角色的发音都保留。'
    issues, rows = audit(f)
    assert not issues, issues
    assert rows[0]['line'] == 1 and rows[0]['source'] == [3.2, 4.6]
    with tempfile.TemporaryDirectory() as tmp:
        review_exports(cli, Path(tmp), copy.deepcopy(f))
    book = director.book(f, project.validate(f))
    raw = book['takes']['C01']
    card = book['shots'][1]
    assert '3.2–4.6s' in raw and '1.2–2.6s' in card['motion']
    for prompt in (raw, card['motion']):
        assert '等我一下。' in prompt and '同期对白' in prompt and '海水拍打礁石' in prompt
        assert '只录现场环境声' not in prompt and '无声画面' not in prompt
    assert '等我一下。' not in card['opening'] and '等我一下。' not in book['takes']['C02']
    cue['end'] = 5.2
    assert director.take_prompt(f, 'C01') == raw and not audit(f)[0]
    cue['end'] = 5.7
    assert audit(f)[0]
    cue['end'] = 5.6
    for k, v in (('window', None), ('window', [4.2, 8.4]), ('window', [4.3, 5.6]), ('evidence', '待填')):
        tmp = copy.deepcopy(f)
        tmp['captions'][1]['mouth'][k] = v
        assert audit(tmp)[0]
    for contradiction in ('不加对白', 'No dialogue', '静音', 'Mouth remains closed', '嘴巴不动'):
        tmp = copy.deepcopy(f)
        tmp['takes']['C01']['prompt'] += contradiction
        assert audit(tmp)[0]
    cue['speaker'] = 'other'
    assert audit(f)[0]
    cue['speaker'] = 'O'
    f['shots'].append(dict(copy.deepcopy(s), id='S03'))
    assert audit(f)[0]
    f['captions'].append(dict(cue, start=8.2, end=9.6, mouth=dict(cue['mouth'], window=[8.2, 9.6])))
    assert not audit(f)[0] and director.take_prompt(f, 'C01').count('等我一下。') == 1
    f['captions'].pop()
    f['shots'].pop()
    cue['mouth']['route'] = 'sync'
    assert audit(f)[0]
    cue['mouth']['tool'] = '逐帧手绘'
    prompt = director.take_prompt(f, 'C01')
    assert not audit(f)[0] and '逐帧手绘' not in prompt and '只演口型' in prompt
    cue['start'] = 3.4
    cue['mouth']['window'] = [3.4, 5.6]
    assert audit(f)[0]
    cue['mouth'] = dict(route='offscreen', evidence='全程只拍听者的反应，画外声音从右边来。')
    assert not audit(f)[0] and audit(f)[1][0]['shots'] == ['S02', 'S01']
    f['speech'] = 'mixed'
    cue['kind'] = 'dialogue'
    f['captions'].insert(1, dict(start=1, end=2, text='往年也一样。', speaker='N', kind='narration'))
    assert not audit(f)[0] and [r['route'] for r in audit(f)[1]] == ['narration','offscreen']
    f['sound'] = 'silent'
    assert audit(f) == ([], [])
    print('PASS: dialogue planning, edited timing, preview ranges, independent line reviews and native audio safety.')


if __name__ == '__main__':
    main()
