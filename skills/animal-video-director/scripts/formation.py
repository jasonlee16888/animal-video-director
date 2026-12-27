"""Stage a group action, then compare watched intervals with the intended formation."""
import hashlib
import json
from pathlib import Path
import dailies
import usable
from project import dump, ident, load, local, need

DIRECTIONS = dict(right="向画右", left="向画左", near="向镜头", far="远离镜头", hold="原地")


def add_commands(sub):
    p = sub("formation", "stage a group turn or check observed counts, direction and continuity")
    p.add_argument("take")
    p.add_argument("--plan", type=Path, help="JSON plan, defaults to takes[TAKE].formation")
    p.add_argument("--scan", type=Path, help="flag excess bright or dark silhouettes using a local JSON window")
    p.add_argument("--picture", action="store_true", help="inspect the registered picture replacement")
    p.add_argument("--observed", type=Path, help="completed source-frame observations for this take")


def prompt(plan):
    need(isinstance(plan, dict), "supply takes[TAKE].formation or --plan FILE")
    for field in ("lead", "group", "landmark"):
        need(isinstance(plan.get(field), str) and plan[field].strip(), "supply "+field)
    phases = plan["phases"]
    need(isinstance(phases, list) and phases, "supply visible phases")
    lines = [f'以{plan["landmark"]}为固定参照，跟住{plan["lead"]}与{plan["group"]}的相对位置。']
    for index, phase in enumerate(phases, 1):
        need(isinstance(phase, list) and len(phase) == 3, "phase needs [count, direction, action]")
        count, direction, action = phase
        need(type(count) is int and count >= 0 and direction in DIRECTIONS
             and isinstance(action, str) and action.strip(), "invalid phase")
        lines.append(f'{index}. {plan["lead"]}可见 {count} 只，{plan["group"]}{DIRECTIONS[direction]}。{action}')
    lines.append("让近处个体先响应，变化沿队列传开，后排保留惯性。遮挡前后沿用同一只动物的花纹、体形和装备，入画与出画要有来路。")
    return "\n".join(lines)


def compare(plan, rows, times, limit, previous):
    """Only compare what a reviewer recorded. Every decoded frame must be accounted for."""
    need(isinstance(rows, list) and rows, "supply watched rows")
    phases = plan["phases"]
    issues = list(previous)
    cursor = 0
    last = 0
    for row in rows:
        start, stop = row["frames"]
        need(type(start) is type(stop) is int and cursor == start < stop < len(times),
             "cover source frames in order without gaps or overlaps")
        cursor = stop
        phase, count, direction = row["phase"], row["count"], row["direction"]
        need(type(phase) is int and 1 <= phase <= len(phases), "unknown phase")
        need(count is None or type(count) is int and count >= 0, "invalid visible count")
        need(direction is None or direction in DIRECTIONS, "invalid direction")
        target, way, _ = phases[phase-1]
        src = [round(times[start], 6), round(times[stop], 6)]
        if count != target:
            issues.append(dict(kind="cast", src=src,
                               note=f'第 {phase} 段，{plan["lead"]}应见 {target} 只，' +
                               ("数量待核。" if count is None else f"实见 {count} 只。")))
        if direction != way:
            issues.append(dict(kind="motion", src=src,
                               note=f'第 {phase} 段，群体应{DIRECTIONS[way]}，' +
                               ("方向待核。" if direction is None else f"实见{DIRECTIONS[direction]}。")))
        if phase < last or phase > last + 1:
            issues.append(dict(kind="motion", src=src, note=f"动作次序从第 {last} 段跳到第 {phase} 段。"))
        last = max(last, phase)
        if row.get("fault") is not None:
            kind, note = row["fault"]
            need(kind in dailies.FIELDS and isinstance(note, str) and note.strip(), "invalid fault")
            issues.append(dict(kind=kind, src=src, note=note))
    need(cursor == len(times)-1, "watch through the final source frame")
    report = usable.ranges(times, limit, issues)
    for span in report["candidates"]:
        start, stop = span["frames"]
        span["phases"] = sorted({r["phase"] for r in rows if r["frames"][0] < stop and r["frames"][1] > start})
    found = {p for span in report["candidates"] for p in span["phases"]}
    missing = sorted(set(range(1, len(phases)+1))-found)
    report.update(issues=issues, missing_phases=missing,
                  action="缺少完整动作证据，先找其他机位或局部修复，复核前暂停后续拍摄。" if missing else
                  "逐帧检查候选切点。动作被截断时先试反应镜头，再核对走向、声画与节奏。")
    return report


def process(root, f, a):
    key = ident(a.take)
    need(key in f["takes"], "unknown take")
    plan = load(a.plan) if a.plan else f["takes"][key].get("formation")
    canonical = json.dumps(plan, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    result = dict(take=key, plan_sha256=hashlib.sha256(canonical.encode()).hexdigest(), prompt=prompt(plan))
    ledger = load(root/"ledger.json")
    name = key + (".picture" if a.picture else ".raw")

    def save(suffix, payload):
        rel = f"formation/{name}.{suffix}.json"
        path = local(root, rel)
        inputs = [item.resolve() for item in (a.plan, a.observed, a.scan) if item]
        need(path == root/rel and path not in inputs,
             "use a separate input file for observations and plan")
        dump(path, payload)
        return str(path)

    if key in ledger["media"]:
        identity, media, _, _ = dailies._context(root, f, ledger, key, a.picture, None)
        path = dailies._asset(root, media)
        bound = dict(take=key, picture=a.picture, sha256=identity["sha256"], plan_sha256=result["plan_sha256"])
        duration = ledger["media"][key]["seconds"]
        times = usable.clock(path, duration)
        result.update(bound, frame_count=len(times)-1)
        if a.scan:
            import silhouettes
            scan = silhouettes.scan(path,times,load(a.scan))
            directory = local(root,"formation")
            need(directory == root/"formation","unexpected scan directory")
            directory.mkdir(exist_ok=True)
            frames = sorted({n for hit in scan["alerts"] for n in
                             (hit["frames"][0], hit["inspect"], hit["frames"][1]-1)})
            scan["pages"] = dailies._strips(path,directory,name+"-scan-"+identity["sha256"][:12],
                                              times,frames,320)
            result["scan"] = scan
        if a.observed:
            data = load(a.observed)
            need(type(data.get("picture")) is bool and all(data.get(k) == v for k, v in bound.items()),
                 "stale observations, inspect the current plan and footage")
            prior = dailies.check(root, f, ledger, key, a.picture)
            result["review_decision"] = prior["decision"] if prior else None
            result.update(compare(plan, data["rows"], times, min(duration, f["takes"][key]["seconds"]),
                                  prior["issues"] if prior else []))
            result["report"] = save("report", result)
            return result
        result["template"] = save("template", dict(bound, rows=[]))
    else:
        need(not a.observed and not a.picture and not a.scan, "ingest the take before checking it")
    result["brief"] = save("brief", result)
    return result
