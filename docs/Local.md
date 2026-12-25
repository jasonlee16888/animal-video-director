# 在本地重做动画

[返回首页](../README.md) · [下载样片和字幕](Downloads.md) · [用 Google Flow 拍新镜头](Flow.md)

<a id="install"></a>

## 安装

把 [skills/animal-video-director](../skills/animal-video-director) 整个文件夹放进客户端的 `skills` 目录，保留 `scripts`、`examples` 和 `references`。也可以让[助手代为安装](../README.md#start)。如果只想在命令行跑示例，直接克隆仓库即可。

<a id="render"></a>

## 先跑一条

下面以 Linux 或 WSL 为例。准备 Python 3.9+、FFmpeg 和 ffprobe。默认带字幕导出需要 libx264、AAC、libass 和中文字体，示例使用 Noto Sans CJK SC。

~~~bash
git clone --depth 1 https://github.com/jasonlee16888/animal-video-director.git
cd animal-video-director
AV="$PWD/skills/animal-video-director"
python3 "$AV/scripts/avd.py" doctor
~~~

按想看的画风安装额外依赖，任选一条。每次换一个新输出目录。

| 样片 | 额外依赖 | 运行命令 |
|---|---|---|
| A1 露天影院 | 支持 C++17 的 g++ 或 clang++ | `python3 "$AV/scripts/demo.py" A1 ../cinema` |
| B2 仓鼠 | Bash、C++17、Cairo | `python3 "$AV/scripts/demo.py" B2 ../acorn` |
| B4 企鹅 | NumPy、Pillow 9.1+ | `python3 "$AV/scripts/demo.py" B4 ../penguins --hd` |

B3 蜜蜂和 B6 黑猫分别用 C++ 和 Python 重绘。[查看这两条的无声渲染命令](Widescreen.md#render)。

先打开输出目录里的 **`exports/v01/captioned.mp4`**。同目录有无字版 `clean.mp4`、`captions.srt`、`captions.ass`、封面、抽帧图、剪辑表和检查报告。

| 要改什么 | 命令末尾加上 |
|---|---|
| A1、B2 保留拟音和环境，去掉普通话 | `--voice none` |
| A1、B2 保留普通话，去掉字幕 | `--voice zh --lang none` |
| A1、B2 普通话配英文字幕 | `--voice zh --lang en` |
| B4 换成晚霞 | `--twilight` |
| 只要画面 | `--silent` |

A1 和 B2 默认有普通话内心独白。B4 有拟音、配乐和字幕，没有人声。`demo.py` 会按样片原来的故事重新绘制画面。想改编故事，先看下面的动作分解，再调整对应的程序。

<a id="styles"></a>

## 三部样片的分镜和源码

| 想让观众注意什么 | 先试这一种 | 适合拍什么 |
|---|---|---|
| 谁挡住了谁，谁在偷偷得利 | [A1 电影三维](#a1) | 职场寓言、反转广告、双人对手戏 |
| 它说要走了，爪子却没松开 | [B2 彩色手绘](#b2) | 萌宠日常、情绪短剧、治愈小故事 |
| 第一只已经停下，最后一只还在加速 | [B4 像素剧场](#b4) | 群体行为、趣味科普、追逐喜剧 |

<a id="a1"></a>

### A1　电影三维　｜　最佳观影位

<div align="center">

<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3d5ff4a459d4bc28a1b5fbe1e4cece53b881a98f/media/a1-voice-zh.mp4"><img src="../media/a1-zh.gif" width="600" alt="白兔挡在银幕前，灰兔心想，我花钱来看耳朵的？"></a>

**[▶ 中文配音版 · 10 秒](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3d5ff4a459d4bc28a1b5fbe1e4cece53b881a98f/media/a1-voice-zh.mp4)　·　[仅字幕](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@14baab5ab6db2cc89cbd185193a78ec6fb039981/media/a1-zh.mp4)　·　[无字版](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@14baab5ab6db2cc89cbd185193a78ec6fb039981/media/a1.mp4)　·　[中文 SRT](https://github.com/jasonlee16888/animal-video-director/blob/main/skills/animal-video-director/examples/a1/zh.srt)　·　[渲染和镜位](../skills/animal-video-director/examples/a1)**

</div>

**“我花钱来看耳朵的？”**

一只兔子往高处跳，另一只兔子开始东躲西藏。第三个角色直到后半段才出场。狐狸不用说一句推销词，连木箱该卖给谁都不用问。

- **看耳尖。** 脚掌先踩实，耳朵再弹起来。视线被挡晚了半拍，观众才有时间先看清船。
- **听木箱。** 第一次是兔子落下的闷响，第二次是木箱擦过草地，最后听见一枚硬币落袋。
- **换个镜位试试。** 如果从侧面拍，观众只会看见兔子跳高。回到灰兔肩后，才会跟它一起着急。

<details>
<summary><b>同一组演员，下一集拍《最后一排》</b>　展开复制指令</summary>

~~~text
用 $animal-video-director 延续 A1 的黄围巾灰兔、橙围巾白兔和绿马甲狐狸。
这次灰兔提前两小时到场，抢到最前排。它得意地抬头，只看到银幕底下的木板。
狐狸推来一把能往后倒的椅子。先试灰兔仰头、耳尖碰到后排、尴尬慢慢缩回去这段。
保留蓝调夜色和灯串，观众视角必须能看出它离银幕太近。
~~~

</details>

<a id="b2"></a>

### B2　彩色手绘　｜　再存一颗

<div align="center">

<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3d5ff4a459d4bc28a1b5fbe1e4cece53b881a98f/media/b2-voice-zh.mp4"><img src="../media/b2-zh.gif" width="600" alt="仓鼠鼓着腮帮卡在自家门外，怀疑门变窄了"></a>

**[▶ 中文配音版 · 20 秒](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3d5ff4a459d4bc28a1b5fbe1e4cece53b881a98f/media/b2-voice-zh.mp4)　·　[仅字幕](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@14baab5ab6db2cc89cbd185193a78ec6fb039981/media/b2-zh.mp4)　·　[无字版](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@14baab5ab6db2cc89cbd185193a78ec6fb039981/media/b2.mp4)　·　[中文 SRT](https://github.com/jasonlee16888/animal-video-director/blob/main/skills/animal-video-director/examples/b2/zh.srt)　·　[原画和动作](../skills/animal-video-director/examples/b2)**

</div>

**“门怎么变窄了？”**

仓鼠刚说完“就拿这一颗”，就把自己吃成了进不了家门的形状。好不容易挤掉那颗橡果，两只爪子终于空了。看它接下来盯着哪里。

| 这一拍 | 画面里发生的事 | 表演要点 |
|---|---|---|
| 拿 | 爪子从壳两侧合上 | 橡果等爪子抓稳再离地 |
| 卡 | 脸颊顶住门框，吊灯开始晃 | 门框始终一样宽，挤变形的是脸 |
| 放 | 橡果弹走，视线一路追过去 | 字幕说“算了”，眼睛已经出卖它 |
| 回头 | 身体还朝着门，爪子先伸出去 | 留点时间，让观众先猜到它又要干什么 |

<details>
<summary><b>同一只仓鼠，下一集拍《帮你尝一口》</b>　展开复制指令</summary>

~~~text
用 $animal-video-director 拍一条 B2 彩色手绘短片，20 秒，保留仓鼠的青绿围巾。
它帮朋友切蛋糕，每切一刀都觉得两边不一样大。它把大块的边啃齐，另一块又显大了。
固定俯拍，蛋糕每次真的少一小口。朋友敲门时，仓鼠把两粒一样大的蛋糕屑推到盘子正中。
中文内心戏只给三句，切下最后一刀后不再说话。
~~~

</details>

<a id="b4"></a>

### B4　像素剧场　｜　第一只刹车的企鹅

<div align="center">

<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@14baab5ab6db2cc89cbd185193a78ec6fb039981/media/b4-zh.mp4"><img src="../media/b4-zh.gif" width="600" alt="雪花落上企鹅领队的喙，队尾小企鹅在心里喊，队长，忍住啊"></a>

**[▶ 播放中文字幕版 · 20 秒](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@14baab5ab6db2cc89cbd185193a78ec6fb039981/media/b4-zh.mp4)　·　[看无字版](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@14baab5ab6db2cc89cbd185193a78ec6fb039981/media/b4.mp4)　·　[中文 SRT](https://github.com/jasonlee16888/animal-video-director/blob/main/skills/animal-video-director/examples/b4/zh.srt)　·　[队列和运动](../skills/animal-video-director/examples/b4)**

</div>

**“排最后，肯定最安全。”**

雪花落在领队鼻尖。它打了一个喷嚏，最倒霉的却是队尾那只戴黄帽子的小家伙。

- **第一遍盯红围巾。** 从雪花碰到喙，到喷嚏带起一团白雾，跟跑镜头突然停住。
- **第二遍看脚。** 企鹅往右跑，急刹车却一只接一只往左传。每只企鹅都晚一点知道前面发生了什么。
- **第三遍找黄帽子。** 小家伙贴冰滑行，字幕让出整片天空。等它落地，再把字挪到上面，让观众看清谁站到了第一排。

<details>
<summary><b>让同一群企鹅解释高速公路上的幽灵堵车</b>　展开复制指令</summary>

~~~text
用 $animal-video-director 做一条 B4 像素科普片，横屏 30 秒。
一队企鹅沿环形冰道滑行，没有路障。第一只为躲雪花慢了一点，后面每只都迟半拍再减速。
俯拍跟住红围巾，再固定机位看拥堵往后移动。换一轮，让每只之间多留一个身位。
配中文字幕，清楚标明这是简化演示。先给我看两轮动作差异，再做完整解说。
~~~

</details>

<a id="dub"></a>

## 把自己的录音放进影片

### 已经录好整段人声

从仓库根目录运行。第一条把仓鼠的台词放回原片，第二条换成你自己录好的干声。人声出现时，原音轨会自动降低，停顿时恢复。

~~~bash
AV="$PWD/skills/animal-video-director"
python3 "$AV/scripts/dub.py" media/b2-zh.mp4 ../hamster-dub --example B2
python3 "$AV/scripts/dub.py" media/b2.mp4 ../my-version --voice ../my-voice.wav
~~~

新文件在输出目录里的 `dubbed.mp4`。这里用的是已经录好的台词。新台词可以导入自己的录音，也可以让助手调用已授权的配音工具。仓库不包含私人音色、账号或密钥。

[逐句导入、字幕对齐和混音](../skills/animal-video-director/references/voices.md) · [配音和字幕示例](Guide.md#voice)

<a id="mixed"></a>

### 旁白、角色和自录台词分开导入

下面接着用[给灰兔配一句](Guide.md#mixed)的例子。先准备好已剪好画面的本地工程和实际要用的录音。命令只负责安排时间和混音，不会生成或克隆声音。

**1. 核对说话顺序。** 新建工程可加 `--speech-mode mixed`。已有工程在 `film.json` 中设 `"speech": "mixed"`。每句都写明说话人 `speaker`，旁白用 `"kind": "narration"`，对白用 `"kind": "dialogue"`。把下面的 `../影院工程` 换成你的工程目录，从仓库根目录运行。

~~~bash
AV="$PWD/skills/animal-video-director"
P="$PWD/../影院工程"
PRIVATE="$PWD/../影院录音"
python3 "$AV/scripts/avd.py" plan "$P"
cat "$P/voice-plan.json"
~~~

这例有四句，依次是旁白、灰兔、白兔、旁白。画面上只显示、不念出来的字标 `"spoken": false`，不占录音编号。以实际生成的 `voice-plan.json` 为准。

**2. 按角色放好录音。** 在仓库外的 `../影院录音` 里放四句人声和一条与画面对齐的 `影院.wav` 环境声。在同一目录新建 `voices.json`，文件名写相对路径，角色名要和工程一致。

~~~json
{
  "speakers": {
    "旁白": ["开场.wav", "收尾.wav"],
    "白兔": "白兔回应.wav"
  },
  "lines": {
    "002": "灰兔自录.m4a"
  }
}
~~~

先按 `lines` 指定的编号放入灰兔的声音，再从 `speakers` 里按顺序取其余录音。需要两人同时说话时，先在本地把人声合成一条对齐全片的音轨，用 `--voice` 代替 `--voice-map`，字幕单独对时。

**3. 导出带字幕版。** 在同一个终端继续运行。已有版本叫 `v01` 时，换一个新版本名。

~~~bash
python3 "$AV/scripts/avd.py" conform "$P" --voice-map "$PRIVATE/voices.json" --room "$PRIVATE/影院.wav"
python3 "$AV/scripts/avd.py" cut "$P" v01 --require-voice --burn
~~~

已完成画面审核的 Flow 工程，用这一条替代上面两条。

~~~bash
python3 "$AV/scripts/avd.py" flow-finish "$P" v01 --voice-map "$PRIVATE/voices.json" --room "$PRIVATE/影院.wav" --captioned
~~~

**4. 只换灰兔那一句。** 把 `voices.json` 里 `002` 对应的文件名换成 `灰兔轻声版.m4a`。若改了台词或起止时间，重新运行 `plan`，核对行号。保留其他录音，按第 3 步重新对齐整份清单，导出到 `v02`。

自录文件、清单和参考音频都留在本地。工程内也会保存录音副本。对外分享前只选准备用于公开播放的成片和字幕，不上传整个工程、私人录音或音色编号。

<a id="captions"></a>

## 用无字版重做字幕

无需重画或重新建模。下面从无字片重做一份英文版，再用你编辑过的 SRT 做另一份。每条命令都把结果写进新目录，复制原音轨。

~~~bash
AV="$PWD/skills/animal-video-director"
python3 "$AV/scripts/captions.py" media/b2.mp4 ../acorn-en --style B2 --example en
cp "$AV/examples/b2/zh.srt" ../my-acorn.srt
# 在文本编辑器里改好 ../my-acorn.srt，保存为 UTF-8 后运行下一行
python3 "$AV/scripts/captions.py" media/b2.mp4 ../acorn-v2 --style B2 --srt ../my-acorn.srt
~~~

要保留强调词和位置，用项目里的 `film.json` 配合 `--json`，或改 [B2 双语时间表](../skills/animal-video-director/examples/b2/captions.json) 再运行 `--example zh`。自己剪过长短的影片请重新对时。

## 写新故事或检查项目

<details>
<summary><b>从空白项目开始，或者先看 32 秒竖屏分镜</b></summary>

~~~bash
AV="$PWD/skills/animal-video-director"
# 空白项目。下一步让助手写入角色、动作、镜头和字幕
python3 "$AV/scripts/avd.py" new ../alarm --story --idea "柴犬叼回被扔掉的闹钟" --style B2 --ratio 9:16 --mode preview

# 一份可直接检查的完整分镜。以下命令不调用视频服务
python3 "$AV/scripts/avd.py" new ../cinema-plan --template cinema
python3 "$AV/scripts/avd.py" plan ../cinema-plan
python3 "$AV/scripts/avd.py" status ../cinema-plan
~~~

打开 `../cinema-plan/board.md` 看逐镜动作、验收点和字幕。每段模型提示词都在 `prompts/` 里。剪辑清单在 `edit.json` 里。恢复旧工程先运行 `status`，核对已导入素材和未确认的生成任务。

</details>

<details>
<summary><b>开发者检查和制作手册</b></summary>

~~~bash
AV="$PWD/skills/animal-video-director"
python3 tests/workflow.py
python3 tests/dubbing.py
python3 tests/workflow.py "$AV/examples/a1/foley.m4a"
python3 tests/flow.py
python3 tests/test_conform.py
python3 tests/test_voice_cuts.py
python3 tests/test_styles.py
python3 tests/test_story.py
node tests/flow_browser.js
~~~

`workflow.py` 检查分镜、额度、任务中断、素材导入、混音和字幕。`dubbing.py` 检查配音和输出文件保护。`flow.py` 与 `flow_browser.js` 检查本地任务恢复和模拟网页，不访问账号。其余测试覆盖对白对时、画风和故事复核。

画风测试检查 12 套配色、9 个试拍工程和 24 个不同画幅的自定义项目。故事测试覆盖原句保留、镜头衔接、改稿后重新复核、无字幕和无配音要求。

[导演指令](../skills/animal-video-director/SKILL.md) · [画风手册](../skills/animal-video-director/references/styles.md) · [工程命令](../skills/animal-video-director/references/commands.md) · [字幕制作](../skills/animal-video-director/references/captions.md) · [成片复查](../skills/animal-video-director/references/review.md)

</details>
