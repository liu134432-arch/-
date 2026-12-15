# 真人口播音效

根目录下的「音效库」供助手、中文试听页和 Slip Sound 共用。Python 3.11+、FFmpeg 9 和 FFprobe 已在本工作站配置。下列命令在 AI-Video-Workspace 运行，示例 python 指本项目的 .venv/Scripts/python.exe。

## 工作站日常操作

- 双击「试听音效.cmd」或浏览器打开「音效库/试听.html」，按关键词、用途或编号试听。收藏保存在当前浏览器内，与管理器的收藏相互独立。
- 「打开音效管理器.cmd」使用已校验的 Windows x64 便携版，配置目录指定为 cache/slip-sound/profile。首次默认打开音效库，若未自动定位，可按 Ctrl+O 选择「音效库」。助手直接使用 cache/sound-index.json，不要求开启 MCP 或提交令牌。
- 自备录音放入「音效库/SFX13_自定义收藏」等分类目录。双击「刷新音效库.cmd」，再刷新试听页。Slip Sound 内需重新索引。分类下的「库」由程序维护，保留其文件名和内容。建议把裁剪后另存的新文件放到自定义收藏。
- 脚本按文件 SHA-256 去重，不跨格式判定同一录音。扩展待选区保留无法可靠归类的素材。检索时用空格分词，默认只显示本地文件。用户自备音效需核实授权。

## 重新部署

以下步骤供另一台已配好包装项目的机器使用。GitHub 的 ZIP 不含子模块文件。确认仓库目录名称为 animation。基础包仅需 SFX Kit，另外两个项目按需取回。首次安装或下载需要网络。install 仅下载校验便携程序，open 才会启动它。

~~~powershell
git -C animation submodule update --init --depth 1 -- tools/sfx-kit tools/slip-sound
python animation/sound/library.py install
python animation/sound/library.py fetch catalog
python animation/sound/library.py build
python animation/sound/library.py check
python animation/sound/library.py search "金属"
python animation/sound/library.py search "点击" --all
python animation/sound/library.py open
~~~

fetch catalog 只取扩展目录并建索引。手选远端 ID 时运行 python animation/sound/library.py fetch lib-对应编号，仅向 GitHub 请求该清单内的文件并复核 SHA-256。全量扩展可另行执行 git -C animation submodule update --init --depth 1 -- tools/free-sfx-library 后重建索引。完整扩展音频约 2.07 GB，Git 和本地音效工作副本另占空间。常规包装与搜索不发起下载。

已有 speech/pack.py 的兼容工作站执行 python animation/sound/connect.py 接入。它先备份包装入口到 cache，遇到不兼容版本会退出。独立动画仓库本身不含语音识别、素材或整个包装工作站。

## 选择和回改

新建任务默认 sfx 为 auto。方式 off 只出原声，manual 读取准备任务目录的 sfx-plan.json。自动规则读取动画、透明层和字幕线索，优先图层，保留至少 2.5 秒间隔，以 5.5 秒约一个提示为初始密度。无合适点位时只输出原声版。语义、画面内已有音效及具体落点需人耳复核。不会自动添加车间实录或背景音乐。

~~~json
[
  {"at_ms":1100, "id":"whoosh-fast-soft", "gain_db":-10, "reason":"排单表滑入"},
  {"at_ms":4200, "id":"data-number-land", "gain_db":-13, "reason":"数字落定"}
]
~~~

at_ms 为期望同步点，程序扣除素材自身的同步偏移。gain_db 是相对增益，范围 -60 到 0。默认取 SFX Kit 的口播建议再降低 8 dB，其他音效默认 -16 dB。可用 length_ms 指定截取长度，默认最长 3 秒，单次不超过 10 秒。个人文件须另加 rights_confirmed 为 true。仅接受索引 ID，拒绝外部路径。开头不足自动裁去音效前缘，结尾按主片时长淡出。

原声预览 preview.mp4 继续逐轨验证，音效版仅支持单条单声道或立体声音轨。视频码流直拷，音频另混为 AAC，限制峰值。混音失败保留原声预览和诊断信息。每次生成新 SFX_ 子目录，检查 verification.json 后交付。

回改时编辑渲染任务根目录的 sfx-plan.json，运行 python animation/sound/finish.py outputs/PACK_任务名。每次从已通过哈希验证的原声版重新混音。计划、实际增益、源文件和授权索引随输出保留。

## 来源和验收

| 来源 | 版本 | 用途 |
|---|---|---|
| [SFX Kit](https://github.com/wyzowl/sfx-kit/tree/92780e7ab0cdfb557497a988089c47f46e8c7412) | 92780e7 | 320 条 CC0 音效及同步数据 |
| [Slip Sound](https://github.com/Stuyk/slip-sound/releases/tag/v2.3.1) | 1f4527c | GPL-3.0-or-later，独立程序 |
| [Free SFX Library](https://github.com/Robj1925/free-sfx-library/blob/813cc8a0956de622a273504a2d173e1462894e3b/LICENSE-NOTES.md) | 813cc8a | 扩展目录与来源声明，按具体子包查看 licenses |

第三方音效依各来源声明使用。索引保留原始路径、来源与校验值。仓库只跟踪版本引用、代码、模板和说明，不提交个人素材、索引、日志、成片或可执行文件。

在工作站运行 python speech/test_pack.py 与 python speech/test_studio.py，再将第一项输出的 8 秒合成预览所在目录传给 python animation/sound/test_sound.py outputs/PACK_任务名。验证双版本、去重、时间边界和实际音频差异。
