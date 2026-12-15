# 口播动画工作台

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

## 来源

[Lemo-Opuscar by Lemomo (LemoLab)](https://github.com/lemomo-ai/lemo-opuscar) · [风格画廊](https://lemomo-ai.github.io/lemo-opuscar/zh/)。核心代码的 MIT 许可和改动见 NOTICE.txt 与 LICENSES。上游风格文档、示例和第三方材料有各自的许可，详见 [上游声明](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/LICENSE)。此仓库不含付费 API、自动发布或在线语音服务。
