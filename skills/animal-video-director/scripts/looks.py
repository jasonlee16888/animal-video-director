"""Portrait pilots. Only the art direction carries over into a custom brief."""

LOOKS = {
    "A2": {
        "name": "超写实动物电影", "title": "抓个正着",
        "look": "Live-action wildlife cinematography at animal eye level. Natural anatomy, fine guard hairs and real contact shadows. Use practical light and restrained lens travel. Keep the eyes and the causal prop readable. Comedy through hesitation, never a human grin.",
        "hook": "它嘴里还叼着赃物，已经想好借口了。",
        "world": "Rainy blue alley, warm bakery behind a half-open steel shutter. Low fixed lens at puddle height. Preserve the wet reflections and clear gap under the shutter.",
        "cast": {"R": "One real wet raccoon with a black mask and ringed tail, carrying one pink sprinkled doughnut in its teeth."},
        "beats": [
            ["0–2 秒", "浣熊一爪踩进水坑，白光扫到脸上，另一只爪子悬在半空。", "0–2s Its planted forepaw splashes. A flashlight grazes its mask and the other paw stops mid-step."],
            ["2–5 秒", "它盯着光源，耳朵往后贴。甜甜圈上掉下一粒彩糖，落进水里。", "2–5s It stares into the beam, ears folding back. One sprinkle drops into a puddle. Keep the ring-shaped pastry clamped in its mouth."],
            ["5–8 秒", "它把悬着的爪子轻轻放回原地，盯着镜头，倒退一步。", "5–8s It sets the raised paw back, then backs up one short step without breaking eye contact. No talking."]
        ],
        "check": "前爪落地有水纹，退步不滑脚。粉色甜甜圈始终只有一个，牙齿咬住同一处。",
        "story_beat": "excuse",
        "sound": "手电照住脸后再进心声。借口说完，木管乐才接过来。保留雨中转身的脚步声。",
        "line": ["R", 2.10, 4.28, "那个……我来退货的。", "退货", "像临时编借口，一口气录完。那个后犹豫一下，尾音越来越轻。", "bottom"]
    },
    "B1": {
        "name": "日系治愈动画", "title": "伞往这边偏",
        "look": "Hand-painted Japanese slice-of-life animation. Watercolor distance, delicate colored contours, flat cel shadows, restrained warm rim light. Redraw moving silhouettes on twos, animate small environmental rhythms independently. Quiet observational framing. No 3D plastic sheen.",
        "hook": "伞一直往小猫那边偏，直到它自己挪了过来。",
        "world": "Wet coastal station at sunset, receding local train, red paper umbrella, hydrangeas and rippled reflections. Keep both animals in profile, locked two-shot.",
        "cast": {"D": "Seated russet Shiba with cream cheeks and blue collar, supporting the one curved umbrella handle in its mouth.",
                 "K": "Tiny damp grey tabby with white paws facing the dog beneath the red canopy."},
        "beats": [
            ["0–2 秒", "一滴水从柴犬露在伞外的耳尖滑下。小猫抬头看见了。", "0–2s A drop slips from the dog's exposed ear. The kitten looks up at that ear."],
            ["2–5 秒", "小猫踩过浅浅的积水，挪了两小步，贴着柴犬的前腿坐下。", "2–5s The kitten takes two tiny steps left through shallow water, then sits against the dog's front leg. Preserve the size difference."],
            ["5–8 秒", "柴犬轻轻偏头，伞沿收回来，终于遮住两颗脑袋。", "5–8s The dog angles its head just enough to center the umbrella over both. The handle stays at its muzzle. Their reflections settle together."]
        ],
        "check": "猫爪触水后倒影散开。弯柄随犬吻转动，伞面保持完整，两只耳朵最后都在伞下。",
        "story_beat": "visual",
        "sound": "只留雨点敲伞、两声浅浅的踩水声和渐远的电车声。让出最后一秒给两只动物。"
    },
    "A5": {
        "name": "微缩世界摄影", "title": "方糖救援队",
        "look": "Practical tabletop miniature photographed with a macro lens. Oversized familiar objects establish scale. Raking window light picks out tiny fabric stitches, material grain and surface tension. Keep contact points together in a narrow focus plane. No fake tilt-shift blur.",
        "hook": "方糖快化了，救援队只有一把茶匙。",
        "world": "Inside one large teal cup of swirling coffee. Teaspoon on left, white sugar cube on right, tiny red-and-white rescue ring between them. Croissant far behind. Camera near the liquid surface.",
        "cast": {"M": "One small brown rescue mouse, rolled yellow hood and worn teal overalls, feet braced inside the spoon, forepaws gripping a single string tied to the ring."},
        "beats": [
            ["0–2 秒", "咖啡卷起泡沫，小鼠放松一点绳子，救生圈顺着水流滑到方糖下面。", "0–2s The mouse pays out a little line. A small wave slides the ring under the nearer corner of the sugar cube."],
            ["2–5 秒", "方糖一角搭上圈沿，小鼠蹬住勺底往后拽，勺尖跟着一沉。", "2–5s With the cube resting on the ring like a raft, the mouse leans back and pulls. The taut string dips the spoon tip."],
            ["5–8 秒", "救生圈托着方糖靠上勺边。绳子一松，小鼠一屁股坐进了勺子里。", "5–8s The loaded ring bumps the spoon, the line slackens and the mouse lands on its rump inside the spoon. Keep the landing in focus."]
        ],
        "check": "先托住再拉。绳子两端始终连着爪子和救生圈，方糖没有穿过圈沿。勺尖下沉后回弹。",
        "story_beat": "call",
        "sound": "绳子绷紧才喊。先听到绳子摩擦，再听勺边轻响。最后留出水声，让观众自己看结局。",
        "line": ["M", 3.05, 4.95, "撑住啊，别化了！", "别化了", "一边往后拽一边冲方糖喊，后半句急一点，别另起一口气。", "top"]
    },
    "A6": {
        "name": "史诗奇幻电影", "title": "最后一班云鲸",
        "look": "Mythic cinematic naturalism. Compose tiny close silhouettes against a monumental living landscape. Use layered atmospheric perspective, low sun and a single coherent wind. Large masses ease in slowly, small details react quickly. Keep the decisive contact legible. No montage or speed ramps.",
        "hook": "赶最后一班车的小狐狸，等来了一头背着山城的鲸。",
        "world": "Cloud canyon at sunrise. Fox on the left cliff, whale already close on the right. Backlit profiles. The near pectoral fin points to the ledge. Keep paw and fin tip in a clear gap against the clouds.",
        "cast": {"F": "Small russet fox with a long windblown red scarf and one raised front paw.",
                 "W": "Enormous blue sky whale carrying ridges, a tiny mountain town and waterfalls along its back. One visible amber eye and one long near flipper."},
        "beats": [
            ["0–2 秒", "狐狸抬着爪子没敢迈步。巨鲸慢慢眨了一下眼，红围巾被风吹直。", "0–2s The fox hesitates, paw in the air. The whale slowly blinks once. The red scarf streams left."],
            ["2–6 秒", "鲸鳍缓缓靠上悬崖，鳍尖垂下一道水帘，停在狐狸脚边。", "2–6s The existing near flipper eases left until its tip is level with the ledge. Water trails off its edge. The town stays anchored to the whale."],
            ["6–8 秒", "狐狸把前爪轻轻搭上去。爪垫下亮起一点蓝光，顺着鲸鳍向远处传开。", "6–8s The raised paw presses onto the now still flipper. Only at contact a soft blue ripple travels away from the paw. Hold a steady wide frame."]
        ],
        "check": "鲸鳍先停，狐爪后落，最后才发光。接触瞬间轮廓清楚，鲸背的山城和瀑布保持位置。",
        "story_beat": "visual",
        "sound": "远处一声低沉鲸鸣，爪尖触到鲸鳍时风声减弱，水滴声和光圈一起散开。留住最后一秒的回响。"
    }
}


def board(code):
    art = LOOKS[code]
    beats = art["beats"]
    cues = []
    if "line" in art:
        who, start, end, text, accent, delivery, pos = art["line"]
        cues.append(dict(speaker=who, start=start, end=end, text=text, accent=accent,
                         direction=delivery, position=pos, emphasis="fade"))
    return dict(title=art["title"], brief=art["hook"], style=code, ratio="9:16", fps=24,
                world=art["world"], cast=dict(art["cast"]), sound_note=art["sound"],
                story_beat=art["story_beat"],
                takes={"C01": dict(cast=list(art["cast"]), seconds=8,
                                   first_frame=f"assets/{code}.jpg",
                                   prompt="Single continuous shot. " + " ".join(b[2] for b in beats))},
                shots=[dict(id="S01", take="C01", src=[0,8], before=beats[0][1],
                            action=beats[1][1], after=beats[2][1], check=art["check"])],
                tracks=[], captions=cues)
