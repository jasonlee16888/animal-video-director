"""Camera treatments for fresh A2 briefs. Persist the choice, not a live classification."""
import re

# A frame describes observable state. The cue belongs to motion, even when off screen.
PROFILES = {
    "cinema": {
        "name": "电影级萌宠写实",
        "look": "Cinematic live action with tactile, natural textures.",
        "setting": "Layer the location around one trace of use. Leave the path of action clear.",
        "framing": "Compose near subject height. Keep the telling detail clear against a softer, recognizable background.",
        "light": "Shape depth with motivated side light and natural bounce. Keep local whites and shadow detail.",
        "reaction": "Let one small change of attention precede the main movement.",
        "review": "观众先看到了什么细节，才明白它为什么动？检查主体经过明暗交界时的影子。",
    },
    "candid": {
        "name": "生活纪实",
        "look": "Candid everyday footage with unpolished detail.",
        "setting": "Keep incidental wear, imperfect spacing and the layout of an everyday place.",
        "framing": "Frame from a plausible bystander's position with the surroundings still legible.",
        "light": "Keep the existing mix of practical and ambient light with ordinary exposure.",
        "reaction": "Allow a brief interruption in an ongoing action at its own pace.",
        "review": "它原来在忙什么？机位有没有提前追向还没发生的动作？保留自然停顿。",
    },
    "wildlife": {
        "name": "自然纪录片",
        "look": "Natural history field footage with habitat context.",
        "setting": "Keep habitat scale, cover and a recognizable terrain feature in the frame.",
        "framing": "Observe from a credible distance. Allow natural occlusion and preserve the subject's route.",
        "light": "Match sky, weather and reflected light from the terrain. Keep natural camouflage.",
        "reaction": "Let a species-specific response follow a cue in the habitat without playing to camera.",
        "review": "地形、风向与行为是否相符？遮挡后能否辨认行进路线？勿把猜测写成动物的意图。",
    },
}

LABELS = {"setting": "场景美术", "framing": "构图", "reaction": "细微反应"}
STILL_STATES = {
    "observe": "Hold the opening posture.",
    "approach": "Leave a visible gap at the intended contact point.",
    "carry": "Show the existing support and contact point.",
}


def choose(idea):
    """CLI fallback only. The director can select explicitly from context or references."""
    # Exclude common negated directions in the terse CLI form. A human brief still takes precedence.
    brief = re.sub(r"(?:不要|别用|避免|不想要|别整成|不拍|\bno |\bavoid )[^，。！？；,;.!?]*", "", idea.casefold())
    for code, profile in PROFILES.items():
        if profile["name"] in brief:
            return code
    for code, pattern in (
        ("candid", r"随手拍|随拍|抓拍|监控|偷拍感|手机拍|手机记录|家用录像|home video|candid|phone footage|cctv"),
        ("wildlife", r"野生动物|野外观察|野外跟拍|野外拍摄|生态纪录|自然观察|栖息地|野生鸟类|wildlife|nature documentary|natural history"),
        ("cinema", r"电影感|大片|超级英雄|冒险|cinematic|superhero"),
        ("candid", r"日常|生活记录|vlog|everyday|slice of life"),
    ):
        if re.search(pattern, brief):
            return code
    return "cinema"


def profile(f):
    if "photography" not in f:
        return None
    code = f["photography"]
    if f["style"] != "A2" or f.get("realism") != 1:
        raise ValueError("photography requires A2 with realism 1")
    if not isinstance(code, str) or code not in PROFILES:
        raise ValueError("choose photography cinema, candid or wildlife")
    return PROFILES[code]


def layers(f, config):
    """Honor shot-specific choices without appending contradictory preset directions."""
    selected = profile(f)
    if not selected:
        return {}
    values = {k: config.get(k, selected[k]).strip() for k in (*LABELS, "light")}
    if config.get("animal", True) is None:
        # Inserts can have physical activity, but no implied animal performance.
        if "reaction" not in config:
            del values["reaction"]
        if "framing" not in config:
            values["framing"] = "Frame the visible detail in relation to its surroundings."
    return values


def opening(f, key):
    import realism
    import series
    stage, config = realism.options(f, key)
    view = layers(f, config)
    # Keep still generation independent of the final pose, camera move and timecodes.
    rows = [f"One live-action photograph, {f['ratio']}. No text or logos.",
            profile(f)["look"], f["world"], series.lines(f, key), view["setting"], view["light"], view["framing"],
            STILL_STATES[stage], config.get("opening", "")]
    if "formation" in f["takes"][key]:
        group = f["takes"][key]["formation"]
        rows.append(f'位置参照 · {group["landmark"]}。开场可见{group["lead"]} {group["phases"][0][0]} 只。')
    return "\n".join(row.strip() for row in rows if row.strip()) + "\n"
