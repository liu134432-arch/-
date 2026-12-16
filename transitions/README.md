# 真人口播转场

[GL Transitions](https://github.com/gl-transitions/gl-transitions/tree/fb93ad347452b5050dfac660ec5a60fe8b3977bf) 固定在 tools/gl-transitions。本版本有 482 个 GLSL 文件。首选目录 presets.json 只启用 16 个文件，均标有 MIT，预览页保留作者和许可证。其余文件未接入，使用前逐个确认许可与参数。无须安装自定义 FFmpeg 或云端插件。

## 本地使用

打开工作站根目录的「转场预览.html」可在 Chrome / Edge 选择编号、拖动进度、慢放或重播。每个编号下有建议用途。示例图为结构示意，不能作为工程案例使用。输出视频只在指定的全屏覆盖区间内加入效果，保留用户原有剪点和原声。默认依旧直切，不给每个镜头自动加效果。

在包装任务 packaging.json 的单项 overlays 中按需填写 transition_in 和 transition_out。两项都可省略。以下例子要求已有对应的 3 秒以上空镜。

~~~json
{"file":"media/broll/示意.mp4","start_ms":1000,"end_ms":4000,"in_ms":0,"transition_in":"T03","transition_out":"T09"}
~~~

| 用途 | 转场编号 |
|---|---|
| 日常口播 | T01 柔和叠化、T02 柔焦过渡、T03 横向对照、T04 缓动推页 |
| 车间运动 | T05 甩镜横移、T06 纵向甩镜、T07 快速推近、T08 立柱遮挡 |
| 技术演示 | T09 工程蓝图、T10 中心开窗、T11 百叶分片、T12 中线展开 |
| 内容强调 | T13 掠光扫过、T14 短暂入黑、T15 斜刷揭示、T16 故障跳切 |

先确认覆盖内容与真实口播相符。入场从覆盖开始时向后计算，出场从覆盖结束时向前计算。转场在新增字幕之前合成，音效仍由原有声音计划控制。透明叠层、可变帧率、非零画面起点、HDR 等场景暂不使用此功能。当前测试仅覆盖 30 fps SDR 合成片。时长按画面帧率取整，入场和出场之间至少留一帧。缓存位于工作站 cache/transition-*，按任务区分。

## 恢复与验证

在带有 speech/pack.py 的 AI-Video-Workspace 内执行，要求工作站现有的 Python 3.14、Git、Node、Playwright Core、Chrome 或 Edge 和 FFmpeg。构建预览页可独立运行，无需口播脚本。新工作站先按动画仓库说明准备本地依赖。

~~~powershell
git -C animation submodule update --init --depth 1 -- tools/gl-transitions
.\.venv\Scripts\python.exe animation/transitions/build.py
.\.venv\Scripts\python.exe animation/transitions/connect.py
.\.venv\Scripts\python.exe animation/transitions/test_pack_fx.py
~~~

connect.py 先在 cache 保存原脚本，重复执行会跳过。测试仅使用合成色块和音调，覆盖无效编号、片段太短、入场、出场、字幕、帧数、音频及源文件校验。
