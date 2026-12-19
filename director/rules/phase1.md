# 真人口播粗剪 · 第一阶段

2026-12-15 ｜ Windows 本地版 ｜ 合成测试通过，待真人原片验收

> 此功能为按需保留。默认使用 [真人口播包装](packaging.md)。仅当用户明确要求本次从原片开始粗剪时使用下列步骤。

## 原片粗剪（可选）

把一条含人声的原片**复制**到项目里的 `media/raw`，保留原件。双击根目录的 **口播粗剪.cmd**，确认本次确需原片粗剪。如果目录里有多条视频，把其中一个文件拖到启动器上。只接受项目内原片，默认处理第一路视频和音频。没有指定工装或家装身份，不会加口头禅、补台词或植入产品号素材。

每次新建 `outputs/IP_日期_时间_随机码/`。先看 preview.mp4，再看 review.json 和 edit-decisions.json。原片和以前的预览保持不变。测试任务的前缀为 TEST，测试源在 cache，保留测试源才能回改测试任务。

### PowerShell 命令

在项目根目录执行。第一行自动选择 media/raw 唯一视频，第二行示范指定文件并先审剪点。把示例文件名换成实际文件名。

```powershell
.\.venv\Scripts\python.exe speech/run.py --rough-cut
.\.venv\Scripts\python.exe speech/run.py --rough-cut --input "media/raw/口播原片.mp4" --plan-only
```

### 如何保留一个停顿

在 review.json 找到剪点编号。要恢复第 1 处停顿，可执行下列示例。第二行会把所有候选重新应用。示例路径来自本机测试，真人任务请改成对应的 IP 目录。

```powershell
.\.venv\Scripts\python.exe speech/run.py --revise "outputs/TEST_20261215_123641_a30a82" --restore 1
.\.venv\Scripts\python.exe speech/run.py --revise "outputs/TEST_20261215_123641_a30a82" --restore
```

也可以只编辑 review.json 中的 restore 数组，例如 `[1, 3]`，真实原片回改须明确要求后使用 --rough-cut --revise 指定目录，省略 --restore。列表代表本次全部要恢复的停顿。回改复用识别和静音记录，校验源文件哈希和候选编号。改阈值需要对原片新建任务。

## 输出与审核

| 文件 | 用途 |
| --- | --- |
| preview.mp4 | 1080×1920、30fps、H.264/AAC，等比缩放补边，带临时硬字幕 |
| preview.srt | 独立字幕，已按粗剪后时间轴重排。预览已有字幕，播放时无需再次加载 |
| transcript.json | 原始 ASR 结果，包含源片段和词级毫秒时间码、概率，须核对专业词与数字 |
| source.json | FFprobe 视频和音轨元数据 |
| edit-decisions.json / .csv | 原片与成片的保留、删除区间。CSV 单位毫秒。JSON 含语句映射、待审项和原片 SHA-256 |
| review.json | 对齐后的源片候选位置（秒），按编号恢复停顿 |
| verification.json | 技术参数、完整解码、原片一致性及音视频时长校验 |
| silence.txt / render.ffgraph | 静音记录及渲染参数。仅生成方案时没有渲染参数和视频校验文件 |

默认以 -38 dB、850 ms 作为长静音初筛，匹配识别语句间隔，边界差超过 150 ms 留待复核。每侧至少留 200 ms，向内对齐到 100 ms 的倍数，保护句头句尾。可用 --db、--gap-ms、--pad-ms 调整。保留开头结尾、短停顿、重复和疑似重录。完全相同且至少四字的归一化短句会被标记，近义改口仍须人工判断。低置信度显示 [待确认]，原文保留在转录里。出现重叠字幕或空转录会停止，不强行生成。字幕样式为预览临时设置，长行和语速提醒需要人工复核。暂不插空镜、动画或配乐。

重点检查人声是否断字、口型与字幕是否同步，数字、否定词、专有名词和话意是否正确，字幕是否遮挡人脸。没有参考片时不固定字幕样式和剪辑节奏。真人通过后再更新路线图。

## 环境与重建

本机已创建项目 .venv 和 cache/faster-whisper-small。普通使用不需重新安装。测试环境为 Windows 11、i5-13420H、约 15.7 GiB 可用物理内存总量、Intel UHD、Python 3.14.7、FFmpeg/FFprobe 9.0.1、Node 24.19.0、npm 11.17.0。未检测到 nvidia-smi，采用 CPU INT8。FFmpeg 需支持 libx264、subtitles、silencedetect 和从文件读取滤镜图。测试片使用 Windows 微软雅黑。音频由 FFmpeg 解码为 16 kHz 单声道，避开本机 PyAV 的 metadata_errors 接口不匹配。

下面只供缺少环境时重建。安装和下载须先获授权。使用现有 Python、Node 和 FFmpeg，模型下载脚本固定版本并校验摘要，实际剪辑时离线加载。不要把原片、日志或模型放进代码分享包。

```powershell
python scripts/check_env.py
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: --no-cache-dir -r speech/requirements-lock.txt
.\.venv\Scripts\python.exe speech/get_model.py
.\.venv\Scripts\python.exe -m pip check
node --test speech/core.test.mjs
.\.venv\Scripts\python.exe -X utf8 speech/test_pipeline.py
```

## 已做验证与边界

- 本机诊断和依赖检查通过。四组单元测试覆盖 100 组模拟时间轴、字幕、未确认区间、重复和静音边界。自动化集成测试包含 --demo、--revise、逐段静音复测、旧文件和源文件哈希核对。无原片时启动器正确停止。
- Windows 本地语音合成不可用，改用程序合成的音调测试片。Faster-Whisper small 载入成功，纯音调及静音未产生转录。测试片使用独立 test-labels.json 的音调标签，绝不当作语音识别内容。
- 首轮因静音边界偏差 1 至 2 ms 漏掉两处剪点，已改为取可靠交集。最终 11.60 秒压缩到 8.90 秒，恢复第一处变为 10.10 秒。两版解码均通过，音视频时长一致。4 段测试音和字幕时间码边界实测最大差 2.583 ms。抽帧检查未见测试字幕溢出。这个数字只描述测试音与 SRT 时间码，不代表真人识别精度。
- 本次没有真人原片、满意的历史成片和真实空镜。真人口音、环境噪声、断句、术语、语义及字幕布局尚待验证。该项可选验收不影响使用默认包装流程。参考片可随后放入 references/finished，按同一 IP 选 3–5 条。
