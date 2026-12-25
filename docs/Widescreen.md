# 五条 8 秒横屏动画的拍摄笔记

[返回 12 种画风](../README.md#films) · [竖屏试拍](Portraits.md) · [安装导演](../README.md#start)

点图片播放成片。五条都是 1280 × 720，24 帧每秒。前三条有普通话和同步字幕，最后两条保留音效和配乐。

## A3　围巾分你一半

[![狐狸给麻雀让出一段围巾](../media/gallery/a3.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/a3.mp4)

狐狸没有解下围巾。它挑起垂在雪里的那一头，小鸟自己钻了进去。留一段没有台词的时间，看它们把脑袋挨在一起。

围巾一头始终绕着狐狸的脖子，另一头从松散的一条变成裹住小鸟的一圈。给毛边留一侧暖光，才能在雪里看清针脚。

[MP4](../media/looks/a3.mp4) · [原始首帧](../skills/animal-video-director/examples/looks/A3.jpg) · [SRT](../media/looks/a3.srt) · [ASS](../media/looks/a3.ass)

## A4　面团不服

[![面团正要弹起来](../media/gallery/a4.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/a4.mp4)

河马按了一掌，凹痕没消失。它凑过去看，小声嘀咕了一句“这下老实了吧”。面团飞起来糊了它一脸。

掌印留下来才有低头检查的理由。配音落在检查的空隙里，弹起的一刻让给音效。

[MP4](../media/looks/a4.mp4) · [原始首帧](../skills/animal-video-director/examples/looks/A4.jpg) · [SRT](../media/looks/a4.srt) · [ASS](../media/looks/a4.ass)

## B3　花粉过敏

[![护目镜蜜蜂和雏菊](../media/gallery/b3.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b3.mp4)

蜜蜂飞得很稳，嘴上也很硬。雏菊一弹，花粉扑脸。它忍了一会儿，喷嚏把自己掀了个跟头。

身体先翻，条纹围巾慢一拍才甩过来。把护目镜、翅膀、花茎、花粉和远处山坡分开画，就能逐个调整运动速度。

[MP4](../media/looks/b3.mp4) · [本地动画源码](../skills/animal-video-director/examples/b3/bee.sh) · [SRT](../media/looks/b3.srt) · [ASS](../media/looks/b3.ass)

## B5　点水

[![一滴墨悬在丹顶鹤和锦鲤之间](../media/gallery/b5.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b5.mp4)

鹤喙点水，锦鲤腾起，墨滴悬在半空。鱼游走后，鹤又把头低下来。

原镜头中段，鹤的身上短暂多出了一条鱼。成片在第 33 到 67 帧切到同一时间的锦鲤近景，等跃起再回全景。画面里的水纹和声音仍然连续。近景取自同一条 720p 原片，细节会比全景软一些。

[MP4](../media/looks/b5.mp4) · [原始首帧](../skills/animal-video-director/examples/looks/B5.jpg)

## B6　鼻尖上的黑点

[![黑猫飞扑地面上的黑点](../media/gallery/b6.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b6.mp4)

第一扑只伸爪，第二扑整只猫都飞起来。抬起爪子没看见黑点，再看它的眼睛。

点落在白色鼻头上才能看清。第一次扑空轻轻响一下，第二次落地要更重。最后不要用字幕提前告诉观众黑点去了哪。

[MP4](../media/looks/b6.mp4) · [本地动画源码](../skills/animal-video-director/examples/b6/cat.py)

## 试拍自己的故事

A3、A4、B5 的画面来自 Google Flow，各生成一次。B3、B6 使用独立的本地动画程序。5 组都提供首帧、分镜和声音安排。观看和本地规划不消耗模型点数。新剧情请重新构图。

~~~text
用 $animal-video-director 把我提供的故事拍成 B5 东方水墨动画。
先保留故事的主线和结尾，选一个最适合从动物视角看到的瞬间。
横屏 16:9，给我看分镜、声音安排和最容易穿帮的一镜。先不生成视频。
~~~

在仓库根目录运行，下例会在新目录生成分镜和声音计划。将 A3 换成 A4、B3、B5 或 B6 可看其他示例。用新目录保留不同版本。

~~~sh
AV="$PWD/skills/animal-video-director"
python3 "$AV/scripts/avd.py" new ../fox-board --style-pilot A3
python3 "$AV/scripts/avd.py" plan ../fox-board
~~~

<a id="render"></a>

## 在本机重绘蜜蜂和黑猫

本地重绘需要 Linux、FFmpeg 和 libcairo.so.2。蜜蜂还需要 Bash 和 g++，黑猫需要 Python 3。下面两条命令只重绘无声画面，完整混音版见上方 MP4。

~~~sh
AV="$PWD/skills/animal-video-director"
bash "$AV/examples/b3/bee.sh" ../bee.mp4
python3 "$AV/examples/b6/cat.py" ../cat.mp4
~~~
