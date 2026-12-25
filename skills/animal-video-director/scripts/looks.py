"""Single-take pilots. Only the art direction carries over into a custom brief."""

LOOKS = {
    "A3": {
        "ratio": "16:9", "name": "羊毛毡定格动画", "title": "围巾分你一半",
        "look": "Physical needle-felt puppet animation. Real wool fibres in warm rim light. Stepped replacement poses on twos. Keep the tactile wool surface and tiny seams stable.",
        "hook": "小鸟冷得发抖，狐狸低头看看自己围巾的另一头。",
        "world": "A snowy miniature village at twilight. Locked close two-shot. Falling snow, warm distant windows.",
        "cast": {"F":"Rust fox at left wearing one long mustard knitted scarf.", "S":"Shivering grey sparrow at right."},
        "beats": [
            ["0–2 秒","麻雀缩起脖子打了个冷战，狐狸耳朵一动。","0-2s The sparrow visibly shivers and fluffs up. The fox perks its ears and looks down at the loose scarf end."],
            ["2–5 秒","狐狸用一只前爪把围巾末端推到麻雀脚下。","2-5s The fox slowly pushes the loose yellow end across the snow to the bird with one forepaw. The other end stays around its neck."],
            ["5–8 秒","麻雀跳上围巾坐好，缩进绒线里，狐狸低头贴近它。","5-8s The bird hops onto the knit, settles into its folds and stops shivering. The fox leans down to nuzzle it gently."]
        ],
        "check": "围巾从头到尾连着狐狸的脖子。麻雀确实踩上毛线，绒面随重量压低。",
        "story_beat": "call",
        "sound": "狐狸挑起围巾时轻轻招呼一声。小鸟靠近后留给毛线摩擦和音乐。",
        "line": ["F",1.87,4.14,"过来，这儿暖和。","暖和","像怕惊到它一样轻声招呼。","bottom"]
    },
    "A4": {
        "ratio": "16:9", "name": "黏土定格动画", "title": "面团不服",
        "look": "Handmade claymation at 12 distinct poses a second. Matte plasticine, finger marks, visible squash and rebound with conserved volume. Fixed close camera.",
        "hook": "河马按下面团，面团也想按一下河马。",
        "world": "Sunlit mint and peach bakery. One pale yellow dough disc on a wooden board.",
        "cast": {"H":"Lilac clay hippo baker with a tall white chef hat, wearing a coral neckerchief."},
        "beats": [
            ["0–2 秒","河马把悬着的手往面团正中按下去。","0-2s The raised hand presses far down into the center of the dough. The dough spreads outward on the board."],
            ["2–5 秒","手抬起，留下深坑。河马低头凑近看。","2-5s The hand lifts away revealing a deep lasting dent. The baker bends down to inspect it, snout close to the dent."],
            ["5–8 秒","面团猛地弹起来，贴住鼻子。河马眨两下眼。","5-8s The same dough springs straight up and splats onto the snout. The baker recoils, blinking twice in shock. Hat wobbles."]
        ],
        "check": "按压后看得见凹坑，回弹有蓄力，面团飞起后案板上不能还有一个。",
        "story_beat": "excuse",
        "sound": "压下时短促黏响。前半句只在面团安静时说，弹起后留给撞击声。",
        "line": ["H",1.95,3.98,"这下老实了吧。","老实","很得意地小声嘀咕，放松收尾。","bottom"]
    },
    "B3": {
        "ratio": "16:9", "name": "美式复古动画", "title": "花粉过敏",
        "renderer": "examples/b3/bee.sh",
        "look": "Vintage theatrical cel animation. Flowing ink contours, painted parallax backgrounds, rubbery anticipation, decisive silhouette changes, clean holds and short smear drawings.",
        "hook": "越说不怕花粉，鼻子越痒。",
        "world": "Rolling fields, painted blue sky, afternoon sun and a large springy daisy on the right. Track the bee from the side.",
        "cast": {"C":"Round bee with red flying goggles and a striped scarf blowing back."},
        "beats": [
            ["0–3 秒","蜜蜂逆风向右飞，嘴硬说自己不怕花粉。","0-3s The bee battles a headwind, wings buzzing and scarf trailing as a giant daisy enters from the right."],
            ["3–5 秒","花茎弯下又弹回，花粉扑了它一脸。","3-5s The stem bows and springs back. The flower dusts its face in golden pollen. It squints and inhales."],
            ["5–8 秒","蜜蜂打个喷嚏，倒翻一圈，满眼金星。","5-8s The bee sneezes and rolls backwards in the air, then rights itself with little stars circling its head."]
        ],
        "check": "花碰到脸后才有花粉。围巾跟着翻滚，护目镜始终戴在头上。",
        "story_beat": "excuse",
        "sound": "先听翅膀声，再听它逞强。忍住一拍，喷嚏对准翻跟头的起点。",
        "line": ["C",0.83,2.74,"我才不怕花粉呢。","不怕","颇有把握地一口说完。","bottom"]
    },
    "B5": {
        "ratio": "16:9", "name": "东方水墨动画", "title": "点水",
        "look": "Traditional Chinese ink wash animation on rice paper. Living tapered brushstrokes, diluted grey washes, vermilion accents. Express movement through redrawn fluid silhouettes and expanding wet ink.",
        "hook": "鹤喙轻点水面，锦鲤回了它一脸水。",
        "world": "Still misty pond below distant layered mountains. Wide horizontal composition with untouched negative space.",
        "cast": {"C":"Red-crowned crane standing on a rock at left.", "K":"One vermilion koi under its beak."},
        "beats": [
            ["0–2 秒","鹤嘴轻点水面，涟漪向下方的鱼游去。","0-2s The crane dips its beak once. A ring spreads outward across its reflection towards the koi."],
            ["2–5 秒","锦鲤弓身甩尾，水花化成几笔浓墨。鹤迅速缩颈。","2-5s The koi bends in a C and flicks its tail, splashing the crane with a burst of black ink droplets. The startled crane jerks its head up."],
            ["5–8 秒","鱼尾游远，鹤低头望向水中重新合拢的倒影。","5-8s The fish swims off right trailing red. The crane looks down as the broken reflection gently reforms."]
        ],
        "check": "鱼尾发力后才有水花，鹤脚抓住同一块岩石。水中倒影破碎又聚拢。",
        "story_beat": "visual",
        "sound": "先静听水滴，甩尾时放近水花。收尾留一层远风与细小水纹声。"
    },
    "B6": {
        "ratio": "16:9", "name": "极简黑白漫画", "title": "鼻尖上的黑点",
        "renderer": "examples/b6/cat.py",
        "look": "Minimal black and ivory comic animation. Bold solid silhouettes and lively tapered outlines. Snappy redrawn poses, strong rhythmic holds, high contrast. No grey shading.",
        "hook": "黑猫两次扑向一颗黑点。点去哪了，看看它的眼睛。",
        "world": "One loose floor line on an ivory field. A single bouncing ink dot starts on the right.",
        "cast": {"M":"Tuxedo cat with white muzzle, curled tail and a little bow tie."},
        "beats": [
            ["0–3 秒","小猫贴地伏低，扭动后胯，伸爪扑空。","0-3s A cat crouches and wiggles before swatting at the bouncing dot. The dot skips just beyond reach."],
            ["3–5 秒","它蓄力起跳，前爪落在黑点上。","3-5s The cat springs in a high arc over the dot and lands on it with its front paws."],
            ["5–8 秒","抬爪，黑点弹上白鼻头。两只眼睛盯着鼻尖。","5-8s As the paw lifts, the dot pops onto its white muzzle. Cut close. The cat goes cross-eyed staring at its own nose."]
        ],
        "check": "黑点始终只有一颗。落地时爪子压住点，特写里双眼同时向鼻子看。",
        "story_beat": "visual",
        "sound": "黑点轻响，第一次扑空和第二次落地对出轻重，鼻头弹响后留白。"
    },
    "A2": {
        "ratio": "9:16", "name": "超写实动物电影", "title": "抓个正着",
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
        "ratio": "9:16", "name": "日系治愈动画", "title": "伞往这边偏",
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
        "ratio": "9:16", "name": "微缩世界摄影", "title": "方糖救援队",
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
        "ratio": "9:16", "name": "史诗奇幻电影", "title": "最后一班云鲸",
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
    return dict(title=art["title"], brief=art["hook"], style=code, ratio=art["ratio"], fps=24,
                world=art["world"], cast=dict(art["cast"]), sound_note=art["sound"],
                story_beat=art["story_beat"],
                takes={"C01": dict(cast=list(art["cast"]), seconds=8,
                                   first_frame=f"assets/{code}.jpg",
                                   prompt="Single continuous shot. " + " ".join(b[2] for b in beats))},
                shots=[dict(id="S01", take="C01", src=[0,8], before=beats[0][1],
                            action=beats[1][1], after=beats[2][1], check=art["check"])],
                tracks=[], captions=cues)
