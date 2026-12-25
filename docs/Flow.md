# 用 Google Flow 试拍《最佳观影位》

先拍一条 **8 秒、16:9、单镜头** 的动作测试。想看的是白兔的脚有没有踩实、耳朵能不能刚好挡住那艘船。两个角色、一只木箱，暂时别让狐狸进场。

[打开 Google Flow](https://labs.google/fx/tools/flow) · [官方操作说明](https://support.google.com/flow/answer/16353334) · [支持的功能](https://support.google.com/flow/answer/16352836) · [额度说明](https://support.google.com/flow/answer/16526234)

## 1　用这张图做首帧

[![露天电影开场，白兔还在地上，银幕中有一艘帆船](../skills/animal-video-director/examples/a1/flow-seat-first.jpg)](../skills/animal-video-director/examples/a1/flow-seat-first.jpg)

[打开 1920 × 1080 首帧](../skills/animal-video-director/examples/a1/flow-seat-first.jpg)，用文件页的下载按钮保存原图。这一帧来自本地三维样片，画面里没有字幕。不要上传带字视频或私人音色。

## 2　让助手准备试拍

~~~text
用 $animal-video-director 试拍《最佳观影位》。调用 flow-test 分镜，
使用 A1 示例里的 flow-seat-first.jpg 做首帧，横屏 16:9，8 秒，只要一个结果。
先检查 Google Flow 网页里可用的模型和这次需要的点数，报给我，先不提交。
~~~

需要具备相应权限的 Google 账号、受支持的地区和可操作的浏览器。用网页手动做也可以。新建项目，选视频生成，把首帧放在起始帧位置。选择支持这些参数的模型，输出数设为 1，提交前核对界面上的费用。模型和报价以实际显示为准。

### 网页里可直接复制的提示词

~~~text
一镜到底，8 秒，16:9，按上传的首帧开场。傍晚的露天影院，暖黄灯串，绒毛三维动画。
始终只有两只兔子。镜头越过左前景灰兔的肩膀。橙围巾白兔站在木箱右侧，银幕上有一艘白帆船。
0–1.5 秒，先让观众看清帆船。灰兔专心看电影，白兔低头看看木箱。
1.5–3 秒，白兔屈腿，向左前方跳上木箱。脚掌先落稳，长耳朵晚半拍弹起，恰好挡住帆船。
3–6.5 秒，灰兔往左右各探一次头，镜头轻轻跟着它的视线移动。帆船在耳边只露出一瞬。
6.5–8 秒，灰兔回正，耳朵慢慢垂下来。远处海面一直有细小的波光。
保持两只兔子的毛色、围巾、体型和前后关系。木箱固定在原地，双脚不穿过箱面。
全程不切镜头，不添角色，不加台词、文字、字幕或配乐。
~~~

## 3　看清这三个动作，再决定要不要续拍

| 暂停位置 | 看什么 | 哪些情况要重拍 |
|---|---|---|
| 约 1 秒 | 帆船和木箱都能认出来 | 开场船就被挡住 |
| 约 3 秒 | 脚先踩实，耳尖再回弹 | 箱子自己移动、脚悬空、船突然消失 |
| 约 6 秒 | 灰兔歪头，观众短暂看到帆船 | 变成切镜、换角色、耳朵穿模 |

通过后再做后半段和声音。将原始 MP4 下载到工程目录，或交给助手导入。先检查画面，再按新动作的位置放拟音和中文独白。原样片是 10 秒剪辑，声轨不能原封不动套到这 8 秒上。

<details>
<summary>在本地生成分镜和导入已下载的片段</summary>

从仓库根目录运行，换一个尚未使用的输出目录。

~~~bash
AV="$PWD/skills/animal-video-director"
P="$PWD/../flow-seat-test"
python3 "$AV/scripts/avd.py" new "$P" --template flow-test --mode preview --sound silent
python3 "$AV/scripts/avd.py" plan "$P"
python3 "$AV/scripts/avd.py" status "$P"
~~~

打开 `prompts/C01.txt` 查看单镜提示词。若由助手发起计费生成，先按[生成记录说明](../skills/animal-video-director/references/flow.md)记录真实授权和报价。下面演示导入自行下载的 8 秒视频。

~~~bash
python3 "$AV/scripts/avd.py" ingest "$P" C01 "$P/assets/flow-output.mp4"
python3 "$AV/scripts/avd.py" cut "$P" test01 --preview S01:S04 --mute
python3 "$AV/scripts/avd.py" review "$P" test01 --at 2.9
~~~

`exports/test01/preview.mp4` 是静音试拍。若生成结果时长不同，先按实际时间改分镜，保留完整动作。命令行不登录 Google、不代扣额度，也不直接调用视频 API。

</details>

[回到三部样片](../README.md#films)
