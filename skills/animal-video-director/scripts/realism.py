"""Shot direction for new A2 projects. The director supplies observations, never a pixel score."""

import photography

# Versionless A2 projects must keep the exact prompt used for their paid footage.
LEGACY = ("Live-action wildlife cinematography at animal eye level. Natural anatomy, fine guard hairs "
          "and real contact shadows. Use practical light and restrained lens travel. Keep the eyes and "
          "the causal prop readable. Comedy through hesitation, never a human grin.")

AXES = {
    "animal": ("动物外形", "Keep species proportions, markings and joint limits. Follow the animal's attention, no posing."),
    "light": ("自然光", "Expose for available light. Allow shadow on the unlit side and restrained highlights."),
    "camera": ("摄影机运动", "Use a plausible observer position. Keep fixed shots still. On lateral moves, near objects pass faster."),
    "response": ("环境反馈", "Show a local response only where the action reaches the surroundings. Respect solid boundaries."),
    "inertia": ("物理惯性", "Let weight shift before motion, then allow momentum and a delayed settle."),
}
STATES = {
    "observe": ("observed", "Start in an ordinary moment before the turn."),
    "approach": ("separate", "Start with a visible gap. Show first contact, yielding under load and recovery in order."),
    "carry": ("supported", "Begin already supported. Preserve the contact point and shared momentum through the move."),
}
EXTRA = ("light", "camera", "response", "inertia")


def active(f):
    if f["style"] != "A2" or "realism" not in f:
        return False
    if type(f["realism"]) is not int or f["realism"] != 1:
        raise ValueError("expected realism version 1")
    return True


def options(f, key):
    config = f["takes"][key].get("realism", {})
    allowed = set(AXES) | {"opening", "staging"}
    if photography.profile(f):
        allowed.update(photography.LABELS)
    if not isinstance(config, dict) or set(config) - allowed:
        raise ValueError(f"{key}: unexpected realism setting")
    for k, v in config.items():
        if k == "animal" and v is None:
            continue
        if not isinstance(v, str) or not v.strip() or '\n' in v or '\r' in v:
            raise ValueError(f"{key}: give one visible detail for {k}")
    stage = config.get("staging", "observe")
    if stage not in STATES:
        raise ValueError(f"{key}: staging must be observe, approach or carry")
    return stage, config


def directions(f, key):
    stage, cfg = options(f, key)
    lines = {"首帧": STATES[stage][1]}
    if "opening" in cfg:
        lines["首帧"] += " " + cfg["opening"].strip()
    layers = photography.layers(f, cfg)
    if layers:
        lines["拍法"] = photography.profile(f)["look"]
    for field, label in photography.LABELS.items():
        if field in layers:
            lines[label] = layers[field]
    for k, (label, default) in AXES.items():
        value = cfg.get(k, layers.get(k, default))
        if value is not None:
            lines[label] = value.strip()
    return lines


def board(f):
    body = ["## 实拍检查", "", "先看未调色的首帧，静音核对动作。下列是拍摄要求，留到看片时逐项验收。", ""]
    style = photography.profile(f)
    if style:
        body.extend(["### " + style["name"], "", style["review"], ""])
    for key in f["takes"]:
        stage, _ = options(f, key)
        body.extend([f"### {key} · {stage}", ""])
        body.extend(f"- **{label}**　{v}" for label, v in directions(f, key).items())
        if style:
            body.append(f"- 首帧构图　[prompts/opening/{key}.txt](prompts/opening/{key}.txt)")
        if f["takes"][key].get("first_frame"):
            body.append(f"- 看图后记录首帧状态　frame-check PROJECT {key} --state {STATES[stage][0]} --note ...")
        body.append("")
    return body


def add_commands(sub):
    p = sub("frame-check", "record an A2 opening-frame observation before a new generation")
    p.add_argument("take")
    p.add_argument("--state", choices=[v[0] for v in STATES.values()], required=True)
    p.add_argument("--note", required=True, help="actual visible light, position, support and room to move")


def frame(root, f, key, record=None):
    import project as p
    if not active(f) or not f["takes"][key].get("first_frame"):
        p.need(record is None, "frame-check requires a new A2 take with a first_frame")
        return
    stage, _ = options(f, key)
    expected = STATES[stage][0]
    image = p.local(root, f["takes"][key]["first_frame"])
    p.need(image.is_file() and image.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"),
           "check the start-frame file")
    evidence = dict(take=key, state=record.state if record is not None else expected, plan=p.fingerprint(f,key), image_sha256=p.digest(image))
    path = p.local(root, "frame-checks/"+p.ident(key)+".json")
    p.need(path == root/"frame-checks"/(key+".json"), "unexpected frame-check path")
    if record is not None:
        p.need(record.note.strip(), "describe the actual opening frame")
        evidence.update(note=record.note.strip(), time=p.now())
        p.dump(path, evidence)
        p.need(record.state == expected, f"{key}: recorded {record.state}, opening must be {expected}. Adjust staging or replace the frame.")
        return evidence
    prior = p.load(path) if path.is_file() else {}
    p.need(all(prior.get(k) == v for k,v in evidence.items()) and prior.get("note","").strip(),
           f"inspect the current opening first: frame-check PROJECT {key} --state {expected} --note ...")
