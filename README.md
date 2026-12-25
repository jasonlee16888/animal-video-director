<div align="center">

[简体中文](README.md) · [English](docs/English.md)

# Animal Video Director

**动物视频导演**

把一句话拍成一场动物出演的戏。

电影三维 · 彩色手绘 · 像素剧场<br>
从选角、分镜和试拍，到动作、声音、剪辑与成片复查

[看样片](#films)　·　[安装](#install)　·　[给导演一个题目](#start)　·　[复现样片](#render)　·　[制作手册](skills/animal-video-director/SKILL.md)

</div>

<a id="films"></a>

<table width="100%">
<tr>
<td width="33%" align="center"><b>A1　电影三维</b><br><br><a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/a1.mp4"><img src="media/a1.gif" width="100%" alt="露天影院里，白兔跳上木箱，挡住了银幕上的帆船"></a><br><b>最佳观影位</b><br><a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/a1.mp4">▶ 10 秒有声版</a> · <a href="https://github.com/jasonlee16888/animal-video-director/raw/refs/heads/main/media/a1.mp4">下载</a></td>
<td width="33%" align="center"><b>B2　彩色手绘</b><br><br><a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/b2.mp4"><img src="media/b2.gif" width="100%" alt="仓鼠把最后一颗橡果塞进嘴，脸颊向两边鼓起"></a><br><b>再存一颗</b><br><a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/b2.mp4">▶ 20 秒有声版</a> · <a href="https://github.com/jasonlee16888/animal-video-director/raw/refs/heads/main/media/b2.mp4">下载</a></td>
<td width="33%" align="center"><b>B4　像素剧场</b><br><br><a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/b4.mp4"><img src="media/b4.gif" width="100%" alt="极光下，戴黄帽的小企鹅从队尾滑上雪坡，越过整支队伍"></a><br><b>第一只刹车的企鹅</b><br><a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@b30332528b10f21764bdf989d7be3435c4a58b4a/media/b4.mp4">▶ 20 秒有声版</a> · <a href="https://github.com/jasonlee16888/animal-video-director/raw/refs/heads/main/media/b4.mp4">下载</a></td>
</tr>
</table>

动图取自实际影片。点图通过 jsDelivr 播放有声版，或从 GitHub 下载 MP4。三部短片均为原创横屏动画，24 fps，无对白。网页播放版做了压缩，项目内附渲染源码与分轨音频。

> 用动物拍一条关于内卷的短片，别提内卷两个字。

白兔跳上木箱，后排灰兔眼前只剩一对长耳朵。它探了两次头，都没看见那艘船。就在这时候，狐狸推来了第二只木箱。

导演要先把这几秒拍明白。白兔起跳时，船得在。耳朵竖起来时，船得被挡住。灰兔还没掏钱，观众已经知道它要买什么了。

<a id="install"></a>

## 安装

在支持 Agent Skills、能够读写文件和运行本地命令的助手里发送以下内容。

~~~text
请从 https://github.com/jasonlee16888/animal-video-director 安装
skills/animal-video-director，检查本机依赖，并列出三个样片供我选择。
~~~

也可以将 [skills/animal-video-director](skills/animal-video-director) 整个目录放入客户端支持的 skills 目录。保留 examples、scripts 和 references。只想试跑时直接克隆仓库即可。

<a id="start"></a>

## 给导演一个题目

**只要创意和分镜**

~~~text
用 $animal-video-director 把这篇文章改成一则动物寓言。
保留文中的数字，标明哪些情节是虚构的。先给我看分镜。
~~~

**先试一场最难的戏**

~~~text
用 $animal-video-director 拍一只仓鼠，最后一颗坚果让它挤不进自己家门。
彩色手绘。先给我看门框挤住脸颊的那几秒，去掉字幕也要看得懂。
~~~

**直接做完一条新片**

~~~text
用 $animal-video-director 拍一条 20 秒的像素动画。
一群企鹅在追一顶被风吹走的帽子，最慢的那只提前站到了风口。
全自动完成，横屏、无对白，仅用本地工具，不使用付费服务。
~~~

**续集和修改**

~~~text
沿用上一集的灰兔和狐狸，这次让狐狸吃亏。保留角色比例、毛色和围巾。
~~~

~~~text
只改结尾三秒。前面的分镜和音轨保持不变，给我一个新版本。
~~~

## 怎么选画风

| 风格 | 看点 | 做法 |
|---|---|---|
| [A1 电影三维](skills/animal-video-director/examples/a1/README.md) | 视线、空间、真实遮挡和重量 | 示例用软件三维渲染器生成毛发、灯串、反光和景深。另有视频模型制作流程。 |
| [B2 彩色手绘](skills/animal-video-director/examples/b2/README.md) | 小动作、欲望和犹豫 | 用曲线画原画，逐帧控制颊囊、手爪与橡果的接触，分层处理门框和室内外景。 |
| [B4 像素剧场](skills/animal-video-director/examples/b4/README.md) | 群体行为、速度和反转 | 每只企鹅都有自己的位置与反应时间。队伍向前跑，刹车的影响却向后传。 |

选角建议覆盖兔子、狐狸、仓鼠、水豚、企鹅、猴子和柴犬。三部示例提供对应演员的绘制代码。新物种、新故事和竖版需要重新设计造型、动作与镜位。创作由助手完成，命令行负责可重复的制作环节。

<a id="render"></a>

## 本地复现

准备 Python 3.9+、FFmpeg 和 ffprobe，FFmpeg 需要支持 libx264 和 AAC。下列命令以 Linux 或 WSL 为例。每次使用新的输出目录。

~~~bash
git clone --depth 1 https://github.com/jasonlee16888/animal-video-director.git
cd animal-video-director
AV="$PWD/skills/animal-video-director"
python3 "$AV/scripts/avd.py" doctor
~~~

按画风安装所需依赖，任选一条运行。

| 画风 | 额外依赖 | 命令 |
|---|---|---|
| A1 | 支持 C++17 的 g++ 或 clang++ | `python3 "$AV/scripts/demo.py" A1 ../cinema` |
| B2 | Bash、C++17、Cairo | `python3 "$AV/scripts/demo.py" B2 ../acorn` |
| B4 | NumPy、Pillow 9.1+ | `python3 "$AV/scripts/demo.py" B4 ../penguins --hd` |

打开输出目录中的 `exports/v01/clean.mp4`。同目录还有封面、抽帧图、剪辑表和技术检查报告。加 `--silent` 可移除声音。B4 加 `--twilight` 可切换晚霞。三维渲染花费时间较长，可以先按 A1 文档只渲染跳箱片段。

## 自己拍一集

- [角色与编剧](skills/animal-video-director/references/directing.md)包含固定角色档、单集道具状态与改编边界。
- [工程命令](skills/animal-video-director/references/commands.md)包含分镜、素材导入、局部预览、音轨混合、字幕、封面与版本管理。
- [模型拍摄](skills/animal-video-director/references/flow.md)包含参考图、报价、任务记录、中断恢复和人工导入。
- [成片复核](skills/animal-video-director/references/review.md)区分技术检查、画面审阅、复听与观众反馈。

### 常见问题

**必须登录 Google Flow 吗？** 三部本地示例均可离线渲染。另附 [32 秒竖屏电影分镜](skills/animal-video-director/references/cinema.json)，可由有权限的助手通过视频模型制作。它与首页 10 秒本地样片是两个版本。未在本次发布中验证 Flow 在线提交，命令行本身不操作账号。

**能直接把任意文章变成成片吗？** 需要能读到原文且能执行代码的助手。它负责改编、补画和重排表演。只运行 demo.py 会重建指定示例。每个新故事的工作量与可用工具有关。

**声音怎么做？** 示例使用 Sound 生成的独立拟音、环境或配乐轨。新片根据具体动作重新安排。旁白、外部服务和其他生成资源可能另需权限或费用。

**如何验证？** 从仓库根目录运行 `python3 tests/workflow.py`。测试覆盖分镜时长、额度、任务恢复、导入、预览、SRT 和接触帧提取。字幕测试需要 libass 与可用的中文字体。技术测试无法代替按正常速度看片。

## 致谢

双制作路线、样片先行和首页动图展映的设计参考了 [Stickman Video Director](https://github.com/doorlessai/stickman-video-director)。本项目独立编写，示例角色、场景、动画与声音为本项目制作。
