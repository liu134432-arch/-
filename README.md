# 口播动画工作台

[护栏视频剪辑总控](video-control/SKILL.md) · [工作站调用目录](director/rules/剪辑总控.md)

[完整剪辑规则](director/剪辑工作流总清单.md) · [执行手册与更新说明](director/rules/README.md)

[口播剪辑集合工作流](director/README.md) 汇集六个项目，支持离线生成开场、画面、配声审片单和复核记录。

本地用代码生成原创竖屏动画，默认输出 1080×1920、30 fps、H.264 无声视频。示例是订单排队流程示意，订单编号仅供演示。

## 开始

使用 Python 3.10+、Node.js 20+、Chrome 或 Edge 和带 libx264 的 FFmpeg / FFprobe。在本目录执行。首次使用才需要安装依赖。

```powershell
npm.cmd ci --ignore-scripts --no-audit --no-fund
python render.py --stills
python render.py queue --seconds 6 --title "每日排单表" --line "新订单，排在最后" --color FF542D
```

每次写入独立的 outputs/MG_… 目录，包含 animation.mp4、request.json 和 verification.json。接入 AI-Video-Workspace 时使用工作站的 outputs 和 cache。可选 540x960、720x1280 和 1080x1920，时长 4 至 15 秒，中文字体优先使用系统微软雅黑。可用 PLAYWRIGHT_CHROME 指定浏览器位置。

## 用其他风格制作

```powershell
python render.py --list
python render.py --style swiss-motion
git submodule update --init --depth 1 upstream
```

前两条查询 99 种风格和参考路径，最后一条按需取回完整上游。已接入的 queue 场景无需下载子模块。更多风格请让编程助手按对应 STYLE.md 和具体分镜创作新场景。索引不会自动将任意一句话变成成片。

每个新场景在 scenes 下新建独立英文小写目录，提供 index.html 和本地脚本，按指定时间确定性绘制。页面提供 window.DUR、window.render(t) 和 window.READY。先检查关键帧、中文排版和真实工艺，再执行 python render.py 场景名。只渲染可信的本地代码，不把原片、客户资料、密钥或生成视频提交到公开仓库。

## 配套工具

| 工具 | 仓库内位置 | 用途 |
|---|---|---|
| [Charles Video Maker](tools/charles-video-maker) | `tools/charles-video-maker` | 视频制作流程、素材合成、字幕与画面检查 |
| [OpenCode Lemo-Opuscar](tools/opencode-lemo-opuscar) | `tools/opencode-lemo-opuscar` | OpenCode 风格查询、导演指令和安装诊断 |
| [Lemo-Opuscar](upstream) | `upstream` | 风格指南与渲染参考 |

三个项目均为固定版本的 Git 子模块。首次克隆使用 `git clone --recurse-submodules https://github.com/liu134432-arch/-.git animation`。已有本地副本时，在本仓库根目录按需执行以下命令。

```powershell
git submodule update --init --depth 1 -- tools/charles-video-maker tools/opencode-lemo-opuscar
python tools/check_tools.py
```

检查命令只读本地文件及 Git 版本，不执行第三方脚本。请用 Git 获取子模块，GitHub 的普通 ZIP 下载不会包含它们的完整源码。

Charles 的工具入口为 `tools/charles-video-maker/skills/charles-video-maker/SKILL.md`。OpenCode 适配器入口为 `tools/opencode-lemo-opuscar/src/index.js`，只在需要 OpenCode 时才按该项目说明配置。取回源码不会自动启用语音服务、上传、发布或全局插件。各项目遵循各自的 LICENSE 和素材授权。

在 AI-Video-Workspace 中，继续使用现有口播包装入口，保留已剪版的剪点、原声和时长。独立动画渲染仍可使用 render.py。上游适配器自带的风格数量可能与本仓库锁定版本不同，以本地风格索引为准。

## 来源

[Lemo-Opuscar by Lemomo (LemoLab)](https://github.com/lemomo-ai/lemo-opuscar) · [风格画廊](https://lemomo-ai.github.io/lemo-opuscar/zh/)。核心代码的 MIT 许可和改动见 NOTICE.txt 与 LICENSES。上游风格文档、示例和第三方材料有各自的许可，详见 [上游声明](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/LICENSE)。本仓库的默认渲染入口不会调用付费 API、自动发布或在线语音服务。

## 真人口播音效

[音效配置与使用](sound/README.md) 提供中文试听、标签检索、动画与字幕落点、可回改混音和独立原声版。SFX Kit、Slip Sound 和 Free SFX Library 按固定提交引用。只需核心库时按说明单独初始化对应子模块，递归克隆还会下载约 2 GB 的扩展音效。个人素材和工作站输出保留在仓库外。

## 口播转场

[16 项中文转场与预览](transitions/README.md) 使用 tools/gl-transitions 的固定版本。只在指定的空镜和动画出入时使用。可独立构建离线预览页。
