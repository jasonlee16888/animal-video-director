"""Choose a vocal treatment from the director's beat and the written cues.

The host watches the action and writes the beat. This module never classifies
pixels or infers an approved recording from a file name.
"""
from project import need
import series

MODES = ("auto", "inner", "dialogue", "narration", "wordless")
BEATS = {
    "visual": ("wordless", "动作本身交代结局，留出环境声和动作声。"),
    "excuse": ("inner", "画面和借口有反差，等角色愣住再让观众听见心声。"),
    "exchange": ("dialogue", "一句话能改变对方的反应，按角色分开表演。"),
    "call": ("dialogue", "角色在向对方喊话，把发力和收声对到动作。"),
    "explain": ("narration", "观众需要画外信息，旁白只补充画面交代不了的内容。"),
}
NOTES = {
    "inner": "先看反应再进心声，保留原有口型。一个念头连着录，字幕可以分两次出。",
    "dialogue": "明确对谁说、对方刚做了什么。按角色分轨，检查回应和嘴部动作。",
    "narration": "按意群录音。关键动作之前收句，不抢画面里的发现。",
    "wordless": "让关键动作有自己的声音。保留空间感，尾音自然收住，不加解释性的台词。",
    "silent": "不输出音轨。字幕单独决定。",
}


def treatment(f):
    mode, beat = f.get("speech", "auto"), f.get("story_beat")
    need(mode in MODES, "unknown speech treatment")
    need(beat is None or beat in BEATS, "unknown story_beat")
    for c in f["captions"]:
        need(type(c.get("spoken", True)) is bool, "spoken must be a boolean")
    if f["sound"] == "silent":
        return "silent", "按静音要求处理。"
    if mode != "auto":
        return mode, "按指定的配音方式处理。"
    if beat and not (beat=="visual" and "story" in f):
        return BEATS[beat]
    # Keep established projects with aligned speech and no subtitles voiced.
    cues = [c for c in f["captions"] if c.get("spoken", True)]
    cast = {c.get("speaker", "lead") for c in cues}
    if len(cast) > 1:
        return "dialogue", "多个说话角色，分开录制后连起来听。"
    if cues or any(t["role"] == "voice" for t in f["tracks"]):
        return "inner", "保留已有单人台词或已对齐的人声。"
    if "story" in f:
        return "inner", "先写角色的心声，再按输入与实拍决定对白、解说或明确无声处理。"
    return "wordless", "没有待说的台词，保留环境和动作声。"


def wants_beds(f):
    """An explicit visual decision survives an old voice stem in a recut."""
    return f.get("speech") == "wordless" or (
        "story" not in f and f.get("speech","auto") == "auto" and f.get("story_beat") == "visual")


def spoken(f):
    if treatment(f)[0] in ("wordless", "silent"):
        return []
    return [c for c in f["captions"] if c.get("spoken", True)]


def plan(f, timeline):
    mode, why = treatment(f)
    total = timeline[-1]["end"]
    lines = []
    notes = []
    for index, c in enumerate(spoken(f), 1):
        actor = c.get("speaker", "lead")
        start, end = c["start"], c["end"]
        previous = lines[-1] if lines else None
        if previous and previous["speaker"] == actor and start-previous["end"] <= .25:
            notes.append(f"{index-1}、{index} 两条字幕紧邻。若是同一句话，连着录成一轨，用 --voice 对齐。")
        lines.append(dict(file=f"{index:03}.wav", speaker=actor, start=start, end=end,
                          text=c["text"], direction=series.direction(f,c)))
    if mode == "wordless" and any(t["role"]=="voice" for t in f["tracks"]):
        notes.append("这次会跳过已有的人声轨。检查字幕是否还需要保留，确认背景里没有对白。")
    if lines and total-lines[-1]["end"] < .35:
        notes.append("收尾离片尾不足 0.35 秒。试听最后一个字和动作余音，必要时提前入句或缩短文案。")
    if mode not in ("wordless", "silent") and not lines and not any(t["role"]=="voice" for t in f["tracks"]):
        notes.append("需要人声。准备台词，或为无字画面提供对齐的完整人声轨。")
    return lines, dict(mode=mode, reason=why, direction=NOTES[mode],
                       lines=len(lines), seconds=total, checks=notes)
