# 《下班前一分钟，老板突然上线了》拍摄记录

[回到首页](../README.md#overtime) · [开声音看完整短片](https://cdn.jsdelivr.net/gh/jasonlee16888/animal-video-director@860a8d10f3194b1c69a44604bdb471d04d1a4dad/media/hamster-zh.mp4) · [下载 MP4](../media/hamster-zh.mp4) · [试拍一条短镜头](Flow.md)

第一集，老板让仓鼠“跑一下这份数据”。电脑旁边放了一只橙色跑轮。

## 三段视频各从哪一帧开始

| 17:59，准备合电脑 | 跑完就下班 | 18:00，又来一条 |
|:---:|:---:|:---:|
| ![手扶电脑，另一只爪子捏着瓜子](../skills/animal-video-director/examples/a1/hamster.jpg) | ![仓鼠在橙色跑轮里蓄势](../skills/animal-video-director/examples/a1/hamster-sprint.jpg) | ![仓鼠的脸颊压在桌上，眼镜歪了](../skills/animal-video-director/examples/a1/hamster-fainted.jpg) |
| 瓜子从爪子里掉下去 | 爪子踩上跑轮 | 握紧拳头，挤出笑脸 |

上面是三张首帧参考图。画面由 Google Flow 的 Veo 3.1 Lite 生成，三个 8 秒镜头合计实扣 30 点。这个数字只对应这一集。短片的中文内心独白、聊天弹窗、配乐、轮轴声和强调字幕都在后期加入。内心独白没有逐字对口型。成片为 9:16 竖屏，720 × 1280，24 帧每秒。

<a id="repair"></a>

## 一次起跑，为什么要切两次镜头

第二段原片里，仓鼠起跑时脚掌越过了跑轮边缘。程序在这段素材第 1.958 秒找到运动变化最大的画面，前后连续九帧能看清脚踩到了哪里。

剪辑时，第 30 帧切到脸，跟着眼镜向右移动。第 58 帧切回全身，跑轮一直在转。28 帧的特写保留了真实冲刺的动作和时长，也避开了脚部穿帮。下一集要重新看片决定切点。

[怎么看接触帧](../skills/animal-video-director/references/dailies.md) · [特写参数与动作对时](../skills/animal-video-director/references/acting.md)

## 从“我不干”到“好的，老板”

最后一段原片里，它在第 6.65 秒露出了门牙。换算到全片是第 22.65 秒。配音提前 0.10 秒进，字幕从第 22.55 秒开始。假如它只点头，备用台词是“收到，老板。” 两个版本都保留前面的停顿。

助手看完原片后标记动作。程序根据剪辑位置换算时间，选出对应的台词和配音指导。如果时间超出镜头、挤到下一句，或找不到对应动作，就需要先改分镜或台词。它不会把旧录音加速硬塞进去。

这一集里，老板只发消息。想试试让老板亲自开口，可以给“再跑一遍”分配另一位演员，仓鼠保留原声。也可以[把其中一句换成自己的录音](Guide.md#mixed)，不用重新生成画面。

## 续拍《老板说只开五分钟》

在项目根目录运行以下命令。两个目录都应是新目录。只生成分镜、参考图和配音计划。第二集沿用角色参考图，尚未生成新场景或成片。

~~~sh
AV="$PWD/skills/animal-video-director"
avd() { python3 "$AV/scripts/avd.py" "$@"; }
avd new ../office-01 --template overtime
avd plan ../office-01
avd new ../office-02 --template five-minutes
avd plan ../office-02
avd status ../office-02
~~~

| 第一集 | 第二集 |
|---|---|
| [下班前一分钟，老板突然上线了](../skills/animal-video-director/references/overtime.json) | [老板说只开五分钟](../skills/animal-video-director/references/five-minutes.json) |
| 3 段原片、12 条台词、3 组消息 | 3 段计划素材、6 个分镜、8 条台词 |
| 看[已完成的成片](../media/hamster-zh.mp4) | 分镜阶段，优先试拍脸颊压下挂断键 |

换个故事可以用下面这段。角色档案保留了金色毛发、奶油色脸颊、圆绿眼镜、薄荷色针织衫和酒红领结，配音计划也会带上说话方式。

~~~sh
avd new ../another-day --cast-preset hamster --idea "老板说可以居家办公"
~~~

新故事由助手补写分镜。已有个人角色可以通过 [cast-lock 和 --cast-from](../skills/animal-video-director/references/series.md) 续拍。上一集的配音文件、付费任务和额度都留在原工程里。跨镜检查能发现参考文件被替换、异常停帧和疑似跳切。角色是否变脸、爪子是否穿模，要结合实际画面判断。

<a id="cover"></a>

## 为什么选第 6.625 秒做封面

<table><tr><td width="35%" align="center">
<img src="../media/hamster-cover.jpg" width="245" alt="第 6.625 秒选出的仓鼠封面">
</td><td width="65%">

**下班前一分钟，老板突然上线了**

17:59，电脑都合上一半了。<br>
老板发来一句“帮我跑一下这份数据”。<br>
在仓鼠公司，这个“跑”字得当真。

图取自第一集第 159 帧，按第 0 帧起算。封面只从前 7.7 秒里选，保留老板的第一条消息，藏住最后一条。

[封面原图](../media/hamster-cover.jpg) · [换标题、换帧或生成无标题版](../skills/animal-video-director/references/publicity.md)

</td></tr></table>

完整成片默认生成本地发布草稿。发布到账号前需要另行授权。仓库提供压缩展示版、两种字幕和制作模板。复用自己的镜头可以跳过生成，新拍时由助手在已登录的 Flow 页面核对实时价格和授权范围。
