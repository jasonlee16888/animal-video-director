# 四部动物短片的剪辑笔记

[回到首页](../README.md)　·　[《接机》拍摄手记](Pickup.md)　·　[视频和字幕下载](Downloads.md)

<a id="behind"></a>

<a id="twoshots"></a>

## 第二个镜头留给谁

### [▶ 别拍了 · 16 秒](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@ce6f1d80da5773fa00293c539b3ba3f2158f3839/media/duet/otter.mp4)

> 海獭答应摄影师拍一张。拍完了，快门还在响。

[![海獭先答应，然后蒙脸，最后又被拍到](../media/duet/otter-scenes.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@ce6f1d80da5773fa00293c539b3ba3f2158f3839/media/duet/otter.mp4)

第一镜里，海獭用海带捂着脸，慢慢沉进水里。到这里就停，观众只看到它躲镜头。

第二镜先让快门安静下来。等它探头，直直看向镜头的那一刻，再按两下。

**“哎，你不说就拍最后一张吗？”**

[看两镜分镜](../skills/animal-video-director/references/otter.json) · [听有声版](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@ce6f1d80da5773fa00293c539b3ba3f2158f3839/media/duet/otter.mp4) · [改台词时间](../media/duet/otter.srt)

### [▶ 一不小心放了场烟花 · 16 秒](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@e4b8615bd89f5c02343208b7fd7ba0b3d6842db5/media/duet/dragon.mp4)

> 小白龙在屋顶打了个喷嚏。一颗火星蹿出去，砰的一声，照亮了半边天。

[![小白龙打喷嚏，金色火星在夜空散开，城里升起红色烟花](../media/duet/dragon-skyline-294dbda6.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@e4b8615bd89f5c02343208b7fd7ba0b3d6842db5/media/duet/dragon.mp4)

金色的火星慢慢落下去。小白龙刚一低头，城里就升起了三道亮光。

小白龙吸了口气，小声说 **“快看，他们在回应我呢！”**

[看两镜分镜](../skills/animal-video-director/references/dragon.json) · [听有声版](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@e4b8615bd89f5c02343208b7fd7ba0b3d6842db5/media/duet/dragon.mp4) · [改台词时间](../media/duet/dragon.srt)

<details>
<summary>看第一镜怎么接到第二镜</summary>

| 海獭快潜下去了 | 小白龙在等火星落完 |
|:---:|:---:|
| ![海獭的衔接帧](../skills/animal-video-director/examples/looks/A2-next.jpg) | ![小白龙的衔接帧](../skills/animal-video-director/examples/looks/A6-next.jpg) |

小白龙这条用了两个 8 秒的 Flow 镜头。第一镜的金色烟花在后期重新制作，第二镜保留了原来的红金色烟花。分镜里附了修改后的提示词，未用它重拍。

这两张来自第二镜开头。拍摄时先从第一镜结尾附近选帧，保留水线、屋脊和主角的位置。换了故事，衔接帧也跟着换。

用 `--style-pilot A2` 或 `--style-pilot A6` 能在本地查看两个镜头的起始图、台词和时间。运行 [分镜命令](../skills/animal-video-director/references/commands.md) 不会提交生成。

</details>

## 本地动画怎么演

<a id="cast"></a>
<a id="a1"></a>

### 兔子看电影，镜头放在后排

> 把“前排一站起来，后排就得跟着站”拍成一条 10 秒的短片。

从侧面拍，能看见白兔跳得多高。换到灰兔肩后，先让你看清银幕上的小船。白兔一跳，船就没了。

| 1.59 秒 | 2.29 秒 | 3.30 秒 | 4.53 秒 |
|:---:|:---:|:---:|:---:|
| ![灰兔视线里的白帆船](../media/seat-peek.jpg) | ![白兔蹬地跳起](../media/seat-jump.jpg) | ![白兔耳朵挡住了船](../media/seat-ears.jpg) | ![灰兔歪头找缝隙](../media/seat-lean.jpg) |
| 看得见船 | 前排起跳 | 只剩一杆小旗 | 灰兔歪头 |

这时，卖木箱的狐狸推来了第二只箱子。

**[▶ 看本地三维版 · 10 秒](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/a1-voice-zh.mp4)**　·　[看同一场戏的 Flow 版 · 8 秒](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@df425386caf558ee8e4825415e6f3ae1eeb5cbb2/media/flow-seat-zh.mp4)

<details>
<summary>同一张首帧，怎么拍出了两个结局</summary>

本地版里，白兔一直站在木箱上。灰兔只好掏钱再买一个。用同一张首帧在 Flow 里试拍，第 4.55 秒，白兔自己跳了下来。

这条素材没重拍。灰兔松了口气，说了声“谢了啊”。等它重新看清银幕，电影已经散场了。

[看剪辑时间表和台词](Flow.md#cut) · [换一组动物试试](Guide.md#cast)

</details>

<a id="b2"></a>
<a id="voice"></a>
<a id="captions"></a>

### 仓鼠卡在门口，先怪门

> 拍一只总觉得家里没零食的仓鼠。它每次都说只拿一颗。

[![仓鼠塞满两腮，被卡在树洞门口。点开播放 20 秒配音版](../media/b2-zh.gif)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/b2-voice-zh.mp4)

**[▶ 听普通话配音](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/b2-voice-zh.mp4)**　·　[只听动作和配乐](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@14baab5ab6db2cc89cbd185193a78ec6fb039981/media/b2.mp4)　·　[下载字幕](../skills/animal-video-director/examples/b2/zh.srt)

| 时间 | 画面和声音 | 仓鼠心里在想 |
|---|---|---|
| 6.70 秒 | 脸颊撞上门框，先听见一声闷响 | 门怎么变窄了？ |
| 11.87 秒 | 橡果弹到脚边，眼睛还跟着它走 | 算了，不要了 |
| 14.72 秒 | 爪子又伸了出去 | 可它还挺大一颗的 |

<details>
<summary>最后一句字幕为什么晚了半秒</summary>

18.17 秒，镜头退到屋里。18.67 秒，仓鼠才补上一句“嗯，就剩两堆”。

开头它说“家里没剩几颗了”。这半秒，刚好够看清地上那两堆橡果。

[看完整台词和时间轴](Guide.md#captions) · [给不同角色试音](Guide.md#voice) · [换成自己的录音](Local.md#dub)

</details>
