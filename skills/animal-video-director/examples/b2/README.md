# 再存一颗 · One More Acorn

A 20-second color animation built from original Bézier artwork, articulated poses, contact timing and procedural paint. The scene is rendered entirely offline. It has no title cards, dialogue, external images or font dependencies.

## 成片和字幕

[中文 SRT](zh.srt) · [English SRT](en.srt) · [双语时间表与强调词](captions.json) · [修改字幕](../../references/captions.md)

在本目录运行下方命令，目标目录需在安装目录外且尚未使用。默认输出带普通话内心独白的中文字幕版、同音轨无字版和两种字幕文件。加 `--voice none` 保留现场声音并关闭人声。加 `--lang en` 切换英文字幕并默认关闭中文人声，`--lang none` 只保留无字片。下文的独立渲染命令适合单独检查画面。

~~~sh
python3 ../../scripts/demo.py B2 /tmp/avd-b2 --hd
~~~

## 本地渲染

在本目录使用 Bash、支持 C++17 的编译器、Cairo 运行库和带 libx264 的 FFmpeg。Linux 上可直接链接 `libcairo.so.2`，其他平台优先使用 `pkg-config cairo`。Windows 可使用 WSL。输出文件名需尚未占用。

```bash
bash render.sh /tmp/acorn.mp4
bash render.sh /tmp/acorn-review.mp4 960 12 4.33
```

默认输出 1600 × 900、24 fps、480 帧无声 MP4。第二条命令渲染开头约 4.33 秒，适合低成本检查抓取和吞咽。后三个参数依次为宽度、帧率、从头渲染的秒数。保持 16:9，宽度用 32 的倍数，支持 320 至 3840。可以用 `CXX` 指定编译器。

## 镜头与声音落点

| 成片时间（秒） | 函数 | 必检查的画面 | 可选拟音 |
|---|---|---|---|
| 0–1.83 | `discovery` | 蕨叶让开，手指先合住壳，再带它离开地面 | 0.9 拨叶，1.7 拿起 |
| 1.83–4.33 | `feast` | 坚果进嘴后，脸颊与耳朵依次回弹 | 3.0 吞咽，3.35 鼓起 |
| 4.33–8.375 | `approach` | 后脚轮流蹬地，撞到拱门后吊灯开始摇晃 | 4.8、5.4、6.0 脚步，6.6、7.9 撞木 |
| 8.375–11.25 | `squeeze` | 视线扫过两边，双爪内推，两颊缩回，橡果飞出 | 9.3 挤压，10.9 弹出 |
| 11.25–13.46 | `bounce` | 橡果越弹越低，仓鼠目光落向左下 | 11.65、12.2 落地，13.0 滚动 |
| 13.46–18.17 | `relapse` | 仓鼠先向门口试探，再扑向橡果，又塞回嘴里 | 15.2 扑抓，16.4 吞咽，17.1 起跑，18.0 撞门 |
| 18.17–20 | `punchline` | 镜头退进屋里，前景露出两堆橡果 | 19.0 落叶，然后留白 |

## 复用与改编

- `Ham` 控制躯干、眼神、耳根、爪位与颊囊体积，`grip` 和 `fingers` 分离道具前后的遮挡。需要改变拿取路径时，检查手指触壳前后各两帧。
- `forest`、`threshold` 和 `pantry` 是独立绘制的层。前景有独立透视速度。保留第一场的视线方向和道具身份，结尾才能成立。
- 改编先改动作因果与接触时刻，再调整具体造型。这个脚本演示一个故事，其他故事需要重新编排动作。换成竖屏时应重新构图和定位边缘道具。
- 默认只渲染画面。按实际剪辑入点重新换算上表时间，另配获准使用的环境声、拟音和对白。

## Render from any directory

Run `bash path/to/render.sh NEW_OUTPUT.mp4 [width] [fps] [seconds]`. Requires a C++17 compiler, Cairo and FFmpeg with libx264. The last argument trims the start-to-finish render to its first N seconds, up to 20. Use the cue table to align independently sourced sound effects. For another story, direct a new pose schedule and revise contact events in `orchard.cpp`.
