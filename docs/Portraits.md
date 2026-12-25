# 四条竖屏试拍记录

[返回 12 种画风](../README.md#films) · [安装](../README.md#start) · [自动试拍流程](Flow.md)

这里保留了最早的四次竖屏试拍。首页 A2 和 A6 已换成[海獭和小白龙的横屏短片](../README.md#twoshots)。点图看对应的 8 秒竖屏样片。每条只生成一次，剪辑用的特写都取自同一段运动画面。

| A2 · 抓个正着 | A5 · 方糖救援队 | B1 · 伞往这边偏 | A6 · 最后一班云鲸 |
|:---:|:---:|:---:|:---:|
| [![浣熊叼着粉色甜甜圈，被手电照了个正着](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@13b32d62f536805a7e861defefa3433fd0bcf6c1/skills/animal-video-director/examples/looks/A2.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@9827052c3794d7783233b354471ded71e68335f3/media/looks/a2.mp4) | [![小鼠蹲在茶匙上，用救生圈捞咖啡里的方糖](../skills/animal-video-director/examples/looks/A5.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@9827052c3794d7783233b354471ded71e68335f3/media/looks/a5.mp4) | [![夕阳下，灰猫伸爪去接柴犬的红伞](../skills/animal-video-director/examples/looks/B1.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@9827052c3794d7783233b354471ded71e68335f3/media/looks/b1.mp4) | [![悬崖边的小狐狸仰头，鲸鳍从云海里升起](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@13b32d62f536805a7e861defefa3433fd0bcf6c1/skills/animal-video-director/examples/looks/A6.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@9827052c3794d7783233b354471ded71e68335f3/media/looks/a6.mp4) |

## 成片里的三个瞬间

每组三帧，从左往右看。下面保留了竖屏试拍当时的画面，方便对照首帧和成片。

| 抓个正着 | 方糖救援队 |
|---|---|
| ![浣熊退回店里](../media/details/a2.jpg) | ![白鼠收绳](../media/details/a5.jpg) |
| 伞往这边偏 | 最后一班云鲸 |
| ![小猫走近柴犬](../media/details/b1.jpg) | ![狐狸接近鲸鳍](../media/details/a6.jpg) |

## 哪些台词留了下来

### 抓个正着

手电照到脸上，浣熊一动不动，前爪还扶着甜甜圈。它连嘴都腾不出来。把“那个……我来退货的”留在心里，等它转身再让木管乐接上。

**试着换个主角**　海獭说生意差的时候，怀里传来贝壳相碰的声音。

### 方糖救援队

原分镜想让救生圈托住方糖，生成的镜头里方糖却被咖啡卷走了。剪辑把“再晚点就化了”改成“撑住啊，别化了！”，留一秒给小鼠看看空绳。中段的爪子特写也避开了画面右侧多出的一截细线。

**试着换个险情**　一颗樱桃滑到水槽边，小鼠用牙线打了个结，刚好卡住果梗。

### 伞往这边偏

猫爪伸向伞柄，雨点落进倒影。原片中途多出一只柴犬，成片切到红伞和猫贴近前腿的特写，保留两只动物依偎的动作。伞柄交接还有点跳，下一次会让柴犬全程咬住伞柄，只让小猫挪位置。

**试着换个场景**　小刺猬用背挡住门缝透进来的光，睡着的小灰鼠松开了被角。

### 最后一班云鲸

小狐狸的爪尖与鲸鳍碰到一起，蓝色的光从连接处扩散。末尾那句独白把惊喜说得太满了。这里用无对白版，让风声减弱，水滴和乐声跟着光圈落下。

**试着换个尺度**　一只山羊轻轻敲了敲冰面，整座冰川睁开眼睛。

## 在本地查看首帧和原分镜

从仓库根目录运行。以下用 A5 方糖救援队举例。换成 B1 可看雨伞，A2 和 A6 会打开新版横屏故事。每次请用一个新目录。下面的命令只在本地准备首帧、分镜、声音安排和提示词，不会上传或消费点数。

~~~bash
AV="$PWD/skills/animal-video-director"
P="../sugar-board"
python3 "$AV/scripts/avd.py" styles
python3 "$AV/scripts/avd.py" new "$P" --style-pilot A5
python3 "$AV/scripts/avd.py" plan "$P"
~~~

打开 `board.md` 看动作，`sound-plan.json` 看配音方式和检查项，`voice-plan.json` 看需要说的台词。分镜会保留开拍时的设想，样片可能因实拍结果改戏。新故事用 `--style A2 --idea "今天没开张"` 创建工程，再为新角色设计首帧。

<a id="compare"></a>

## 同一段画面，听两种版本

这次公开的是已混音的短片。下面的命令适用于你自己的已审片工程，需要独立、已对齐的人声和背景声文件。每次换一个新的导出版本名。

~~~bash
python3 "$AV/scripts/avd.py" flow-finish "$P" v02 --voice "$P/audio/voice.wav" --room "$P/audio/room.wav" --foley "$P/audio/foley.wav" --compare --captioned
python3 "$AV/scripts/avd.py" review "$P" v02 --wordless
~~~

先对比无字幕主片和 `wordless.mp4`。只有人声出现时，主片的背景声才会为它让位。无对白版保留原来的环境和动作声。合成在现场声里的人声需要先单独处理。单独要无对白版用 `--wordless`，全静音用 `sound=silent`。片尾静音超过 0.3 秒会提醒复听，刻意留白可以保留。

[配音与混音手册](../skills/animal-video-director/references/voices.md) · [逐句导入](../skills/animal-video-director/references/conform.md) · [如何按动作改台词](../skills/animal-video-director/references/acting.md)
