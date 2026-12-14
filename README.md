# 回信 · The Reply

![回信 · The Reply](回信-封面.png)

原创中文短片，2 分 08 秒。问话和回话用合成中文人声，其余叙事直接印在画面中。两个版本都含完整画面、中文与立体声，离线即可播放。推荐戴耳机从头看，先不要拖动进度条。

- **[在线观影（GitHub Pages）](https://edgora-ai.github.io/3d-mv/)** · 浏览器直出 720p 在线播放、关灯模式与互动星系入口。
- [1080p 原片（GitHub Release v1.0.0）](https://github.com/edgora-ai/3d-mv/releases/tag/v1.0.0) · 1920 × 1080，24 fps，H.264 High，AAC 48 kHz 双声道（270 MB，托管于 Release 附件）。
- [720p 轻量版](回信-轻量版.mp4) · 1280 × 720，同剪辑（37 MB）。
- [封面](回信-封面.png) · [生成美术构想](余光.md) · [互动星系小品](余光.html)（需联网加载 p5.js，非播放影片所需）。

## 计时方法（含剧情信息）

把截至今天约 138 亿年的宇宙史压缩到 365 天，今天就是这一年的末尾。前半部是跳切的回顾；**从 01:08 发射开始，直到回信抵达，屏幕时间按这个比例连续推进**，不是说整部影片在两分钟内匀速播完一年。镜头中空间距离与大小不按统一比例。信号的光环只表示波前，音效也不是在真空中采集的声音。

换算式：缩尺秒数 = 实际年数 × 31,536,000 ÷ 13,800,000,000。

- 地球约 45.4 亿年前形成，离年末约 120 天，对应九月初。熔融画面向今日地表的转场跨过了数十亿年。
- 智人约 30 万年的历史约合 11 分 26 秒。岩壁手印是后世人类留下痕迹的意象，不能据此给壁画断代。
- 距今约 1.2 万年的早期农业相当于 27.4 秒。西亚已知早期文字约公元前 3400 至 3200 年，相当于 12 秒左右；泥板纹样是美术重构，不是可释读的文物摹本。一个 80 年的人生等于 0.1828 秒。
- 思想实验假设双方在同一近似惯性系中相距 1 万光年且相对静止，真空传播，信息能被接收并理解，对方不耽搁就回传。传输单程 1 万年，往返约 2 万年，约为现有文字史的 3.7 倍。忽略星体运动、星际介质色散、引力时延和收发处理时间。
- 对应片中发射 68.000 秒、彼端收到并回应 90.852 秒、信号回到地球 113.704 秒；声音用采样定位，画面取临近帧。外星收信者、未来城市及废弃观测站均为虚构，绝非对人类结局的预测。

## 事实资料与美术授权

- NASA：[宇宙早期与第一代恒星](https://science.nasa.gov/universe/overview/)、[恒星核合成](https://science.nasa.gov/universe/stars/)、[地球形成](https://science.nasa.gov/earth/facts/)、[光年是距离](https://science.nasa.gov/exoplanets/what-is-a-light-year/)。
- Smithsonian Human Origins：[智人](https://humanorigins.si.edu/evidence/human-fossils/species/homo-sapiens)、[向食物生产过渡](https://humanorigins.si.edu/human-characteristics/humans-change-world)。
- Getty：[Where Did Writing Come From?](https://www.getty.edu/news/where-did-writing-come-from/)。
- 地球昼面、夜灯、云层与银河天幕由 [Solar System Scope](https://www.solarsystemscope.com/textures/) 提供，许可 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。原图经过球面投影、分层、重新配光与调色。影片和封面使用上述改编贴图。其余星系、行星、景观和物件由本项目程序生成。
- 音乐、脉冲与环境音由 [sound.py](src/sound.py) 合成。片中两端的短句以 macOS 自带中文语音 Tingting 合成并作音色与无线电效果处理，无真人音色模仿。

## 验收记录

`ffmpeg -xerror -i 回信.mp4 -f null -` 全片解码，输出 `frame=3072`；轻量版也完成全片解码。`ffprobe` 显示两版视频和音频同为 128.000 秒。原片综合响度 −18.0 LUFS，真峰值 −3.6 dBFS。已从编码后的视频抽取 20 帧复核，约 17 秒的暗场是第一批恒星亮起前的过渡，约 127 秒处是片尾淡出。两版均比对了开场、发射、回应、抵达及尾句的音频片段。

## 制作源码

`src` 保留了按镜头生成画面、混音与编码的程序。程序通过环境变量 `ECHO_WORK` 指向中间素材工作区（默认 `.work/`）。重渲染需要 Apple Metal、Metal Performance Shaders、系统宋体、Python 3 + NumPy / SciPy / Pillow 及 FFmpeg；成片不依赖工作区。`letter.py` 管理时间与字幕、`plates.py` 和 `spiral.py` 生成纹理、`screen.metal` 执行镜头与合成、`render.mm` 驱动渲染、`cut.py` 负责采样与编码。导出命令不会覆盖已有成片。
