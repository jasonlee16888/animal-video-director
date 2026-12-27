# 用 Google Flow 拍《最佳观影位》

灰兔等了整场电影，就想看最后的彩蛋。前排的白兔偏偏这时候跳起来。这个版本只有一个镜头，横屏 8 秒。想把几个镜头接成一集，可以看[打工仓鼠的拍摄记录](Office.md)。

[回到首页](../README.md#flow) · [播放中文成片](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@df425386caf558ee8e4825415e6f3ae1eeb5cbb2/media/flow-seat-zh.mp4) · [下载 MP4](../media/flow-seat-zh.mp4) · [中文 SRT](../media/flow-seat-zh.srt) · [样式 ASS](../media/flow-seat-zh.ass)

拍托举、落地、交接等需要同时控制起点和终点的动作，可以对照[《接机》拍摄手记](Pickup.md)和[双帧操作](../skills/animal-video-director/references/flow.md#首尾帧怎么配)。下面的兔子只用首帧。

拍大场面可以看[《三万大军，败给一只边牧》](Sheep.md)。八条素材各拍一次，先试羊群进门，再回头拍冲锋。[群戏调度与审片](../skills/animal-video-director/references/formation.md)里有这次用来复查第二只狗的参数。

| 开拍前 | 拍完后 |
|:---:|:---:|
| [![露天影院，白兔还在木箱下](../skills/animal-video-director/examples/a1/flow-seat-first.jpg)](../skills/animal-video-director/examples/a1/flow-seat-first.jpg) | [![白兔跃上木箱，挡住灰兔](../media/flow-seat-cover.jpg)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@df425386caf558ee8e4825415e6f3ae1eeb5cbb2/media/flow-seat-zh.mp4) |
| 本地三维动画的第一帧 | Flow 镜头中白兔起跳落地的一刻 |

## 选一段发给助手

### 只查价格

~~~text
用 $animal-video-director 的 flow-test 分镜和配套首帧，
在 Google Flow 里核对 16:9、8 秒、720p、单条视频的实时费用。
只查价格，不生成。
~~~

### 试拍一个镜头，配好声音和字幕

~~~text
用 $animal-video-director 在 Google Flow 拍一条新的 8 秒露天影院短片。
用 flow-test 自带的首帧，横屏。允许上传这张首帧。
只生成一条，最多 10 点，不追加、不升清、不自动重拍。
根据白兔落地的时间调整台词，给灰兔配普通话内心独白，保留停顿，加同步字幕和音效。
直接给我带字幕成片和一个含无字幕版、SRT、ASS 的剪辑包。
~~~

数字是指令示例。请按自己能接受的点数和条数填写。模型、时长和实时费用以当前账号页面为准。想保留审核权，加一句“只给我看试拍，后面等我确认”。

### 已有一段视频，只做后期

~~~text
用这条 MP4 做后期。不要再生成视频。
先看角色实际在第几秒接触道具、转头、停顿，顺着这些动作重写笑点。
保留能用的现场声，重新对齐对白和字幕，给我看成片。
~~~

## 怎么拍，什么时候会停

| 阶段 | 助手做什么 | 什么时候会停 |
|---|---|---|
| 选镜头 | 写角色、动作、前后状态和首帧要求，先试最容易穿帮的一镜 | 只要求分镜或报价 |
| 网页试拍 | 在 Flow 标准视频创作框选择起始帧、比例、模型、时长、分辨率和单个输出，核对报价 | 未登录、上传未获允许、费用不明确、超出预算 |
| 取回视频 | 等待原任务完成，匹配生成记录，选原始尺寸，校验文件、比例和时长 | 任务状态不明，先核对记录，不重复点击 |
| 审片与改戏 | 看实拍，决定保留、改剪，还是先停下来。全自动模式逐镜继续 | 角色变了样、剪不出关键动作、授权次数用完 |
| 声音 | 按实际停顿录制对白、匹配字幕时间，拟音跟接触点对齐，人声出现时压低背景 | 缺少可用录音或配音工具时注明缺项 |
| 交付 | 导出带字幕版、无字幕版、SRT、ASS 和剪辑包。抽帧、检查音轨，再完整观看 | 检查不完整时列出缺项 |

需要能操作网页、上传文件和取回下载的助手，已登录且可用的 [Google Flow](https://flow.google.com/)，以及本地 Python 3.9+、FFmpeg、ffprobe。烧字幕需要 libass 和中文字体。新配音和配乐还需要可用的声音工具，已有录音也能用。

**自动操作由 AI 助手在当前会话里完成。** 网页辅助代码适配英文版标准创作框和受支持的浏览器标签页接口。界面语言或布局变动时，助手要根据当前页面重新核对。单独运行 Python 只能管理工程、账本和本地制作。无需把密码、登录凭证或私人音色写进仓库。

<a id="cut"></a>

## 白兔自己跳下来了

第一版剧本写的是白兔一直站在箱子上，灰兔左右探头都看不到船。生成结果到了第 4.55 秒，白兔主动跳了下来。于是让灰兔先道谢，再揭晓它到底错过了什么。

[![彩蛋版动态预览，点开播放有声成片](../media/flow-seat-preview.gif)](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@df425386caf558ee8e4825415e6f3ae1eeb5cbb2/media/flow-seat-zh.mp4)

| 时间 | 画面处理 | 灰兔说了什么 |
|---|---|---|
| 0.12–1.62 秒 | 先看清船和木箱 | 嘘，彩蛋来了 |
| 2.40–4.10 秒 | 脚掌踩实后切近，让观众跟着探头 | 哎，哥们儿，往边上挪挪 |
| 4.68–5.43 秒 | 白兔跳下，视线恢复 | 谢了啊 |
| 6.39–7.65 秒 | 银幕换成片尾，台词停半拍，两对耳朵垂下来 | 谢早了 |

片尾的“全剧终”是在剪辑时单独加到银幕上的，位置刚好比兔耳朵高一点。换个故事要重新找留白。

**实测范围**　这条横屏样片用了 1 次 Veo 3.1 Lite 生成，当次花费 10 点。升级时在已登录网页验证了首帧、文案、设置和报价，并重新下载了原片。新提交逻辑用了模拟网页测试，未再付费生成。复测时复用了原有画面合成和声音素材。32 秒竖屏版仍是分镜方案。

<a id="resume"></a>

## 本地开发和恢复任务

在仓库根目录执行。下面三条命令可离线检查任务，不会花点数。

~~~sh
AV="$PWD/skills/animal-video-director"
P="$PWD/../flow-seat"
avd() { python3 "$AV/scripts/avd.py" "$@"; }
avd new "$P" --template flow-test --mode auto --sound mix
avd plan "$P"
avd flow "$P"
~~~

需要实拍时，助手按[浏览器执行说明](../skills/animal-video-director/references/flow.md)完成核价和授权检查，再调用[网页辅助代码](../skills/animal-video-director/scripts/flow_browser.js)。`flow-arm` 会先占用对应额度，`flow-receive` 会导入同一条任务的原始下载。中断后回到原目录运行 `avd status "$P"` 和 `avd flow "$P"`。如果看到 `recover`，先从历史记录取回原任务。

已有视频可以跳过网页。将 `SOURCE` 设为自己的原片路径。按实际观片记录填写时点和备注，修改 `film.json` 中的镜头与台词后，按 `voice-plan.json` 的顺序把录音放进 `lines` 目录，命名为 `001.wav`、`002.wav` 等。下面演示按编号导入。要让旁白和不同角色接话，或插入自己录的一句，也可以[用录音清单在本地混音](Local.md#mixed)，无需把录音传到 Flow。

~~~sh
avd ingest "$P" C01 "$SOURCE"
avd flow "$P"
# 在实际看片后填写 TURN_SECONDS 和 OBSERVATION
avd flow-watch "$P" C01 adapt --at "$TURN_SECONDS" --note "$OBSERVATION"
avd plan "$P"
# 以下使用已录好的对白和已对齐的拟音
avd flow-finish "$P" v01 --speech "$P/lines" --foley "$P/impacts.wav" --captioned
~~~

[实际动作与后期](../skills/animal-video-director/references/performance.md) · [分轨和原声选项](../skills/animal-video-director/references/conform.md) · [Google 官方视频说明](https://support.google.com/flow/answer/16353334) · [模型与功能](https://support.google.com/flow/answer/16352836) · [额度说明](https://support.google.com/flow/answer/16526234)
