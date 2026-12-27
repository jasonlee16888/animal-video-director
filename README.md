<div align="center">

# 动物视频导演

**Animal Video Director**　·　给一句话，让动物来演。

[安装](#start)　·　[分镜工作台](#director)　·　[12 部短片](#films)　·　[Google Flow](#flow)　·　[配音与字幕](#casting)　·　[English](docs/English.md)

</div>

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@2ccb49ef4b22f517df3c651689db1a90d8278f43/media/pickup/pickup.mp4"><img src="media/pickup/trailer.gif" width="100%" alt="橘白猫在雷雨里接住一架客机，爪子往下一沉。点画面播放有声正片。"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@2ccb49ef4b22f517df3c651689db1a90d8278f43/media/pickup/pickup.mp4"><b>▶ 接机</b></a><br>
<sub>萌宠英雄片　·　45 秒</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@2be2406132dae19030c703fadc4a715ee808bd02/media/sheep/sheep.mp4"><img src="media/sheep/trailer.gif" width="100%" alt="披甲的羊群冲过山谷，山坡上只有一只黑白边牧。点画面播放有声正片。"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@2be2406132dae19030c703fadc4a715ee808bd02/media/sheep/sheep.mp4"><b>▶ 三万大军，败给一只边牧</b></a><br>
<sub>古装喜剧　·　48 秒</sub>
</td>
</tr>
<tr>
<td width="50%" valign="top">
“年糕，今晚记得来接我呀。”<br><br>
主人让猫去接机。它听懂了，接住了一整架飞机。<br><br>
<a href="docs/Pickup.md">拍摄手记</a> · <a href="docs/Storyboard.md">13 镜分镜板</a> · <a href="media/pickup/pickup.mp4">MP4</a>
</td>
<td width="50%" valign="top">
“报！前方发现敌军！”<br>
“多少人？”<br>
“就……一只。”<br><br>
<a href="docs/Sheep.md">拍摄手记</a> · <a href="docs/sheep-prompts.json">8 条拍摄提示词</a> · <a href="media/sheep/sheep.mp4">MP4</a>
</td>
</tr>
</table>

<div align="center">

点动图看有声正片　·　横屏 16:9　·　普通话　·　[下载影片和中文字幕](docs/Downloads.md)

</div>

给一张宠物照、一段史料，或者一句“老板让我下班前跑一下数据”。助手会按你给的内容写剧本、排分镜。想先看画面，可以停在故事板。想拍成片，可以接入 Google Flow，再用拍回来的素材剪辑、配音、加字幕。

### 两只狗去露营，一只连草坪都想搬

小狗用牙叼起野餐垫，往树荫里拖。镜头别跟得太快，另一只还坐得端端正正，两只前爪刚好按在原来那块草地上。

> 拍成手机随手录的感觉。先让我看看前三秒，再单独放一遍它俩的反应。狗只叫两声，心里想的写在字幕里。管理员在远处说一句“那边也能坐”。

在分镜工作台选 **搭档片段**，可以从第一只开始动，看到另一只反应过来。关掉台词再看一次，看看笑点能不能靠动作留下来。预演按时间切换参考图和文字，拍完再看真实表演。

[搭档怎么接戏](skills/animal-video-director/references/duo.md)　·　[试放前三秒](skills/animal-video-director/references/preflight.md)　·　[给角色选声音](#casting)

<a id="sheep"></a>

## 斥候明明说只有一只

拍《三万大军》时，最先拍的是第 29 秒。山坡上有只狗，山谷里有几千只羊。得先看清那只狗往哪边跑、哪一排羊先拐，观众才会相信，整支大军真的听它的。

| 原片，队尾多出一只狗 | 修复后，留住羊群拐弯的动作 |
| :--- | :--- |
| ![原片局部，两只黑白狗一前一后](media/sheep/before.jpg) | ![同一帧修复后，草地上只有一只黑白狗](media/sheep/after.jpg) |

这两张截自同一条素材的第 42 帧。要是从第二只狗冒头的地方剪掉，领头的羊还没进门。最后跟着它跑过的路线，用旁边的草地和尘土一点点补回去。这条只拍了一次。

[看羊群怎么进门、战鼓为什么停在第 37 秒](docs/Sheep.md)　·　[试一下群戏检查](skills/animal-video-director/references/formation.md)　·　[看三位角色的台词和停顿](skills/animal-video-director/references/beats.json)

<details>
<summary><b>换个故事，也能这么排</b>　把这段发给助手</summary>

~~~text
一群鸭子正横穿马路，领头的突然停下。全队紧急刹车，
最后一只还没反应过来，一头撞上前面那只的屁股。
镜头绕到队伍前面，才发现领头的在等一只蜗牛过斑马线。

先给我横屏分镜，想清楚哪一排先停，哪一排还在往前挤。
蜗牛出现之前，别让旁白和字幕说破。配乐在急刹车时停，
留几声啪嗒啪嗒的脚步。先不拍。
~~~

[查看喜剧的配音、字幕和停乐安排](skills/animal-video-director/references/beats.md)

</details>

<a id="director"></a>

## 飞机有多重，看猫爪往下沉了多少

《接机》里，年糕伸了两次爪。

| 第一次，在窗边 | 第二次，在楼顶 | 托过屋脊 |
| :--- | :--- | :--- |
| ![年糕伸爪去够窗外的小飞机](media/pickup/window.jpg) | ![机腹压到猫爪上，年糕低下头](media/pickup/catch.jpg) | ![白爪托着客机越过屋顶](media/pickup/lift.jpg) |
| 飞机小得能放进掌心。爪子伸出去，碰到的只有玻璃。 | 机腹压下去，腕部也跟着弯。让屋顶留在画面里，看得出它被压低了多少。 | 镜头跟着飞机横移。远山没动，发动机和白爪一起升了上去。 |

原稿给“接住、托起”留了六秒，想一口气拍完。试拍时飞机倒是升起来了，托着它的那只爪子却从机腹下消失了。

最后留下那条素材里 **16 帧抬眼的表情**。前面接下沉，后面接托举。看起来就像年糕喘了口气，才使上劲。

[看第 28 到 34 秒的三处取材、两次切镜和声音时间表](docs/Pickup.md)

### 打开《接机》的分镜工作台

**[在 GitHub 逐镜看图和提示词](docs/Storyboard.md)**　·　[下载离线工作台 HTML](https://raw.githubusercontent.com/jasonlee16888/animal-video-director/main/docs/pickup-board.html)　·　[读取 JSON 导演稿](docs/pickup-prompts.json)

| [03　雷暴](docs/Storyboard.md#s03) | [06　玻璃楼后面](docs/Storyboard.md#s06) | [08　舷窗外的一绺毛](docs/Storyboard.md#s08) |
| :---: | :---: | :---: |
| [![机翼闪过雷光](media/board/S03.jpg)](docs/Storyboard.md#s03) | [![幕墙上映出一只猫眼](media/board/S06.jpg)](docs/Storyboard.md#s06) | [![舷窗被橘毛遮住](media/board/S08.jpg)](docs/Storyboard.md#s08) |

点上面的画面能跳到对应分镜。想复制提示词，把 HTML 下载到电脑上，用浏览器打开。点时间条上的 **09** 看首帧、动作和备选拆法，再点 **T05**，就能看到第 9、10 镜原本怎么合在一条素材里拍。

工作台保留了开拍前的 **13 个分镜、47 个动作节拍、8 段素材计划**，配图取自早期试拍。想看实际剪进正片的部分，可以对照上面的拍摄手记。

<details>
<summary><b>直接在这里读第 9 镜</b>　白爪碰到机腹之前</summary>

**首帧构图**　镜头和掌缘差不多高。白爪从右下方伸进来，机鼻朝左。爪尖离机腹还有半个发动机的距离，中间透着天光。两台发动机都在掌缘外面。

| 这一镜里的时间 | 动作 |
| --- | --- |
| 0 至 0.625 秒 | 机身向左下方滑，白爪跟进，两者之间的亮缝越来越窄。 |
| 0.625 至 1.125 秒 | 亮缝合拢。湿毛从掌心往两边压倒。 |
| 1.125 至 2 秒 | 腕部往下让，雨珠从掌缘甩向右后方，机鼻慢慢止住下坠。 |

**拍完怎么挑**　静音看一遍。先看机腹什么时候碰到爪子，再沿着爪子看回前臂。哪怕只多出一只爪尖，也把那几帧记下来。最后看远山，排除摄影机自己在上下晃。

[看完整导演稿的写法](skills/animal-video-director/references/director.md)　·　[看工具怎样找出可剪的连续画面](skills/animal-video-director/references/action.md)

</details>

<a id="start"></a>

## 拍你的第一条

把这段发给支持安装 Skill、读写文件和执行命令的助手，例如 Codex。

~~~text
请从 https://github.com/jasonlee16888/animal-video-director 安装
skills/animal-video-director，检查本机依赖。先告诉我能做哪些步骤。
~~~

装好以后，像平时讲故事一样说就行。

~~~text
用 $animal-video-director 拍我家狗。它以前一听见“遛弯”就往门口跑。
今天叫了三次都没动静。等我走到玄关，它正叼着我那双落了灰的跑鞋。

拍成 30 秒横屏，像家里随手拍到的。别让狗说话。
先给我看剧本、带图分镜和每镜的完整提示词，暂时不生成视频。
~~~

有宠物照就一起发。把不能改的花色、小动作和结局说清楚。没有参考图的镜头可以先看文字，配图需要可用的绘图工具或你提供的素材。

[手动安装](docs/Local.md#install)　·　[用自家宠物照](docs/Guide.md#photo)　·　[已有视频，直接做后期](docs/Guide.md#voice)

<details>
<summary><b>不用登录，先在本机打开一份两镜分镜</b>　海獭《别拍了》</summary>

从仓库根目录执行。准备 Python 3.9 以上、FFmpeg 和 ffprobe。最后用浏览器打开新目录里的 `storyboard.html`。

~~~bash
AV="skills/animal-video-director/scripts/avd.py"
python3 "$AV" doctor
python3 "$AV" new ../otter-story --template director --mode plan
python3 "$AV" plan ../otter-story
~~~

这两镜用已有首帧重排了快门和对白的节奏。可以[直接读中文提示词](docs/Otter.md)，或[下载海獭工作台](https://raw.githubusercontent.com/jasonlee16888/animal-video-director/main/docs/otter-board.html)。

</details>

<a id="ideas"></a>
<a id="overtime"></a>

## 老板让仓鼠跑一下数据

**[▶ 下班前一分钟，老板突然上线了](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@860a8d10f3194b1c69a44604bdb471d04d1a4dad/media/hamster-zh.mp4)**　·　24 秒　·　[三个镜头的拍摄记录](docs/Office.md)

17:59，老板发来一句“跑一下这份数据”。仓鼠看了一眼电脑，又看了一眼旁边的跑轮。

| 还可以从这里开始 | 第一场戏 |
| --- | --- |
| [自家猫的小习惯](docs/Guide.md#pet) | 白天一亲它就拿爪子推开你。夜视监控里，等你睡着，它又用那两只爪子把你的脸捧住了。 |
| [让猫来演《空城计》](docs/Guide.md#remix) | 城门大开，敌将在城下打开一罐鱼。屋脊后面，齐刷刷竖起一排猫耳朵。 |
| [从一篇文章改编](docs/Guide.md#sources) | 先圈出不能改的事实。再想，哪一件事让动物当场做出来，观众就能明白。 |

这些是新故事的起点。想跟着当下的热梗拍，可以指定平台，让助手先查原片和评论，再写自己的版本。[看看怎么找选题](docs/Guide.md#trends)

<a id="films"></a>
<a id="styles"></a>

## 12 种画风，12 部短片

点封面看有声版。喜欢哪种画风，直接说名字或编号就行。封面按横幅排列，点开保留原片画幅。

<table width="100%">
<tr>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/a1-voice-zh.mp4"><img src="media/gallery/a1.jpg" alt="两只兔子坐在木箱上看露天电影" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/a1-voice-zh.mp4"><b>最佳观影位</b></a><br>
<sub>A1 · 电影三维</sub><br>
<sub>前排一站起来，后排又得掏钱。</sub><br>
<sub>10 秒　·　横屏</sub>
</td>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@ce6f1d80da5773fa00293c539b3ba3f2158f3839/media/duet/otter.mp4"><img src="media/duet/otter.jpg" alt="仰漂的海獭抓住海带，盯着镜头" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@ce6f1d80da5773fa00293c539b3ba3f2158f3839/media/duet/otter.mp4"><b>别拍了</b></a><br>
<sub>A2 · 超写实动物电影</sub><br>
<sub>说好只拍一张，快门却响个不停。</sub><br>
<sub>16 秒　·　横屏</sub>
</td>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/a3.mp4"><img src="media/gallery/a3.jpg" alt="雪地里红狐狸用围巾给麻雀搭了一个窝" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/a3.mp4"><b>围巾分你一半</b></a><br>
<sub>A3 · 羊毛毡定格动画</sub><br>
<sub>围巾的另一头，住进一只麻雀。</sub><br>
<sub>8 秒　·　横屏</sub>
</td>
</tr>
<tr>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/a4.mp4"><img src="media/gallery/a4.jpg" alt="戴厨师帽的河马俯身查看面团" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/a4.mp4"><b>面团不服</b></a><br>
<sub>A4 · 黏土定格动画</sub><br>
<sub>厨师刚松手，面团就还手了。</sub><br>
<sub>8 秒　·　横屏</sub>
</td>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/a5.mp4"><img src="media/gallery/a5.jpg" alt="茶匙上的小鼠试图救回咖啡里的方糖" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/a5.mp4"><b>方糖救援队</b></a><br>
<sub>A5 · 微缩世界摄影</sub><br>
<sub>救生圈还没到，方糖快化了。</sub><br>
<sub>8 秒　·　竖屏</sub>
</td>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@e4b8615bd89f5c02343208b7fd7ba0b3d6842db5/media/duet/dragon.mp4"><img src="media/duet/dragon-gold-b959ce04.jpg" alt="小白龙抬头看金色烟花在夜空散开" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@e4b8615bd89f5c02343208b7fd7ba0b3d6842db5/media/duet/dragon.mp4"><b>一不小心放了场烟花</b></a><br>
<sub>A6 · 史诗奇幻电影</sub><br>
<sub>小白龙打了个喷嚏，整座城都醒了。</sub><br>
<sub>16 秒　·　横屏</sub>
</td>
</tr>
<tr>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b1.mp4"><img src="media/gallery/b1.jpg" alt="柴犬给灰色小猫撑伞" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b1.mp4"><b>伞往这边偏</b></a><br>
<sub>B1 · 日系治愈动画</sub><br>
<sub>伞越打越偏，狗耳朵淋湿了。</sub><br>
<sub>8 秒　·　竖屏</sub>
</td>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/b2-voice-zh.mp4"><img src="media/gallery/b2.jpg" alt="仓鼠伸爪接住一颗橡果" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/b2-voice-zh.mp4"><b>再存一颗</b></a><br>
<sub>B2 · 彩色手绘</sub><br>
<sub>出门的时候，门明明没这么窄。</sub><br>
<sub>20 秒　·　横屏</sub>
</td>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b3.mp4"><img src="media/gallery/b3.jpg" alt="戴护目镜的蜜蜂迎着雏菊飞去" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b3.mp4"><b>花粉过敏</b></a><br>
<sub>B3 · 美式复古动画</sub><br>
<sub>一只蜜蜂，偏偏对花粉过敏。</sub><br>
<sub>8 秒　·　横屏</sub>
</td>
</tr>
<tr>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/b4-zh.mp4"><img src="media/gallery/b4.jpg" alt="红围巾企鹅在冰面上打喷嚏" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/b4-zh.mp4"><b>第一只刹车的企鹅</b></a><br>
<sub>B4 · 像素剧场</sub><br>
<sub>队长打喷嚏，队尾先起飞。</sub><br>
<sub>20 秒　·　横屏</sub>
</td>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b5.mp4"><img src="media/gallery/b5.jpg" alt="丹顶鹤和锦鲤之间溅起一滴墨" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b5.mp4"><b>点水</b></a><br>
<sub>B5 · 东方水墨动画</sub><br>
<sub>锦鲤跃出水，溅起一滴墨。</sub><br>
<sub>8 秒　·　横屏</sub>
</td>
<td width="33%" align="center" valign="top">
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b6.mp4"><img src="media/gallery/b6.jpg" alt="黑猫腾空扑向一个小黑点" width="100%"></a><br>
<a href="https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@3a58a214b1d034c01a44b138d9a6fa8fefd9fd99/media/looks/b6.mp4"><b>鼻尖上的黑点</b></a><br>
<sub>B6 · 极简黑白漫画</sub><br>
<sub>它扑了两次，黑点却不见了。</sub><br>
<sub>8 秒　·　横屏</sub>
</td>
</tr>
</table>

[下载全部样片和字幕](docs/Downloads.md)　·　[横屏拍摄笔记](docs/Widescreen.md)　·　[竖屏拍摄笔记](docs/Portraits.md)

<a id="twoshots"></a>
<a id="behind"></a>

<details>
<summary><b>挑两条连着看</b>　海獭的第二声快门，小白龙等来的三道光</summary>

| 《别拍了》 | 《一不小心放了场烟花》 |
| --- | --- |
| [![海獭捂住脸，又偷偷探头](media/duet/otter-scenes.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@ce6f1d80da5773fa00293c539b3ba3f2158f3839/media/duet/otter.mp4) | [![小白龙望着城里升起的烟花](media/duet/dragon-skyline-294dbda6.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@e4b8615bd89f5c02343208b7fd7ba0b3d6842db5/media/duet/dragon.mp4) |
| 海獭蒙住脸就收尾，会少一个笑点。等它忍不住露出眼睛，摄影师又按了一下快门。 | 小白龙一个喷嚏点亮夜空。等火星落完，城里也升起了烟花。第一镜的金色火星做过后期。 |

[看两条片怎么接镜，还有兔子和仓鼠的剪辑笔记](docs/Scenes.md)

</details>

<a id="flow"></a>
<a id="production"></a>

## 从分镜到成片

| 你想怎么做 | 需要准备什么 | 能拿到什么 |
| --- | --- | --- |
| 先看剧本和分镜 | 一个能读写项目文件的助手。也可以只在对话里写稿 | 角色设定、镜头时间表、逐镜提示词。有本地运行环境就能生成离线工作台 |
| 用 Google Flow 拍 | 已登录的账号，能操作网页、上传参考图和下载视频的助手 | 核价后逐条拍摄，取回原片，审片、选段，再按需要配音、混音和加字幕 |
| 本机制作 | Python、FFmpeg 和相应动画依赖 | 五个能在本机重绘的示例。拍新故事时需要重新设计动作和场景 |
| 换视频模型 | 确认目标工具接收文字、图片还是 JSON | 按素材导出完整提示词，检查字数。导出后由目标工具负责生成 |

### 用 Google Flow 试拍

~~~text
用 Google Flow 拍刚才那只狗。先拍最难的一段，从叼着跑鞋走到门口，
到它把鞋放在主人脚边。盯住鞋带和狗嘴，鞋底落地时才松口。
先给我看参考图、当前模型、画幅、时长和网页报价，等我确认再提交。
~~~

有了预算和上传授权，助手会逐条操作网页，取回素材。遇到网页中断，先查结果和扣点记录。首尾帧能否同时使用、一次生成几秒和花多少点，以当前模型和页面为准。

<details>
<summary><b>拍完发现穿帮，先看看还能剪出几秒</b></summary>

《接机》的托举原片有 192 帧。开头停得太久，中途多出一只爪子。把这两段记进审片表，再要求至少连续 52 帧，工具只找出一段，从第 76 帧一直到片尾。

这个范围留给剪辑师挑。有没有换爪、谁在发力、前后两镜能不能接，仍要看画面。换掉参考图要重新检查，补拍也要在授权范围内。

[第一条 Flow 试片](docs/Flow.md)　·　[双帧检查](skills/animal-video-director/references/flow.md#首尾帧怎么配)　·　[逐帧审片](skills/animal-video-director/references/dailies.md)

</details>

<a id="casting"></a>
<a id="voice"></a>
<a id="captions"></a>

### 配音，先听角色怎么说话

《三万大军》里，将军喊了两遍“保持阵型”。第一遍他还以为队伍听他的。第二遍羊已经往圈里挤了，喊到最后一个字，气都快不够了。

试音时把斥候、将军和牧人的台词连起来听，先看闭上眼能不能分清谁在说。再看同一个将军，两遍命令里能不能听出慌张。[看怎么选声、拆字幕和给反应留时间](skills/animal-video-director/references/beats.md)

可以只配角色对白、只用旁白、混合两种声音，也可以让画面自己讲故事。想给其中一句用自己的声音，可以这样说。

~~~text
开头用纪录片旁白说“为了拍到它自然的一面，摄影师在这里等了一下午。”
海獭第二次探头的时候，换成我上传的录音“你不说就拍最后一张吗？”
先把两句接起来让我听听。结尾留水声和快门声，字幕跟着实际说话的时间走。
~~~

新配音需要语音工具或现成录音。替换人声最好提供干净的环境声轨。成片可交付带字幕版、无字版、SRT 和 ASS。无字版保留声音，需要去掉对白可以另做一版。

**说这句话时，镜头对着谁？** 如果拍的是管理员，就得让他在画面里真的说出那几个字，或者另外用可用的工具对口型。如果拍的是两只狗，管理员可以从画外喊。先在分镜里选好，导出后逐句看开口、停顿和收声。程序会拦下漏检的对白，实际口型要看片确认。[查看三种拍法与验收方法](skills/animal-video-director/references/mouths.md)

[指定每个角色的声音](docs/Guide.md#mixed)　·　[用自己的录音](docs/Local.md#mixed)　·　[字幕时间表](docs/Guide.md#captions)　·　[动作音效](skills/animal-video-director/references/action.md#effects)

<a id="local-films"></a>
<a id="render"></a>
<a id="a1"></a>
<a id="b2"></a>
<a id="b4"></a>

<details>
<summary><b>本地重做样片，或把分镜交给其他模型</b></summary>

[三维兔子、手绘仓鼠、像素企鹅](docs/Local.md#render) 可以在本机重新渲染，仓库还提供[复古蜜蜂和黑白猫的绘制代码](docs/Widescreen.md#render)。本地渲染不花 Flow 点数。

用前面的海獭工程试导出。选择 `generic` 读完整文字，`json` 给程序读取，`i2v` 带首帧信息，`flow` 查看网页拍摄用的素材稿。导出命令不会提交任务。

~~~bash
python3 "$AV" adapt ../otter-story --target json
~~~

[拍摄稿字段说明](skills/animal-video-director/references/director.md)　·　[本地命令](skills/animal-video-director/references/commands.md)

</details>

<a id="sequel"></a>
<a id="kit"></a>
<a id="cast"></a>
<a id="faq"></a>
<a id="downloads"></a>

## 拍下一集

想让打工仓鼠明天再上一次班，可以沿用它的绿框眼镜、办公室和说话习惯。第二集的[六个分镜](skills/animal-video-director/references/five-minutes.json)已经写好，片名叫《老板说只开五分钟》。

[沿用自己的角色](docs/Guide.md#sequel)　·　[挑封面](docs/Guide.md#kit)　·　[常见问题](docs/Guide.md#faq)　·　[反馈问题](https://github.com/jasonlee16888/animal-video-director/issues/new)
