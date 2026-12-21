# 口播剪辑工作流

[护栏视频剪辑总控](../video-control/SKILL.md) · [工作站调用目录](rules/剪辑总控.md)

[完整剪辑规则](剪辑工作流总清单.md) · [执行手册与更新说明](rules/README.md)

适合已经由剪辑师完成粗剪的工装和家装短视频。Python 3.10 以上即可生成审片单，无需网络、模型密钥或第三方 Python 包。请从本仓库根目录运行。

~~~powershell
python director/workflow.py check
python director/workflow.py plan "输入.srt" "outputs/本片审片01"
python director/workflow.py audit "输入.srt" "outputs/本片审片01"
python director/test_workflow.py
~~~

输入也可换成包含 packaging.json 和 captions.srt 的 PACK_ 目录。计划命令只新建目录，已有记录不会覆盖。审片单给出字幕区间内可能有用的画面与声音，plan.json 给出对标清单、指南章节和建议，review.json 保存人工复核。未填写的复核应返回非零状态。字幕变更后需新建计划。

## 在工作站中使用

工作站本机已从 speech/pack.py 的 prepare 调用本仓库，生成在任务目录下的 director 中。若在另一台工作站恢复，请把仓库放到工作站根目录下的 animation，确保工作站根目录已加入 Python 模块搜索路径，在 toolbox.plan_job(out,plan,entries) 后调用以下入口。

~~~python
from animation.director.workflow import on_pack_ready
from video_control import snapshot
on_pack_ready(out)
snapshot(out)
~~~

按 [SKILL.md](SKILL.md) 结合实片工作。现有桌面工程、Charles、Lemo、GL、字幕、音效库和原有选图流程继续使用。程序仅从时间码和已有记录生成建议，不会剪视频、打开云端工具、代替实际试听或擅自向 OpenFilm 写轨道。素材、任务和个人设置均不随仓库发布。

## 六个来源

|上游|用途|许可|
|---|---|---|
|[Open Edits](https://github.com/kevinbadi/open-edits)|对标测量与人工观察|MIT|
|[Rea-Video](https://github.com/JuneYaooo/rea-video)|声音与实帧证据复核|Apache-2.0|
|[Generative Media Skills](https://github.com/calesthio/generative-media-skills)|剪辑取舍和叙事|MIT|
|[DirectorX](https://github.com/LaplaceYoung/dsh-directorx)|分镜、视线和声音桥|Apache-2.0|
|[B-Roll Skills](https://github.com/iart-ai/b-roll-skills)|人物、叠加或全屏演示|MIT|
|[Film Sound Design](https://github.com/YGSWGJR/film-sound-design)|选声、分层、混音|MIT|

[sources.lock.json](sources.lock.json) 记录提交号和文件 SHA-256。knowledge 中保留了 13 份选用指南的原始字节，文档名追加 .txt 防止误加载，许可及上游 NOTICE 保存在各自目录。代码许可不代表第三方素材或音色授权。sources 中的六个 Git 子模块指向上游完整版本，本机按需检出文档。普通克隆不拉子模块也能离线用本流程。如在全新克隆中需要上游完整文件，可执行以下命令。

~~~powershell
git submodule update --init --depth 1 -- director/sources
~~~

## 复核记录

保留 review.json 自动生成的 srt_sha256，reference_notes 填对标时间和听感，feedback 填采用、舍弃的原因和回改意见。对照实际时间轴逐项录入 events，全部核对后才将 coverage_checked 设为 true。每个事件填写下列字段。

|字段|含义|
|---|---|
|at_ms、action|成片实际入点毫秒，动作及同步元素|
|library、id、name|音效库、编号、名称|
|license、licensed|授权依据及是否已确认，确认后填写 true|
|trim_ms、gain_db、listening|截取区间如 [10, 190]、增益数值、实听结论|
|missing_reason|未配声时记录时间、动作与具体原因，保留为待处理项|

audit 不会自动发现未记录的动作，也不验证许可真伪。仍需按时间轴逐项复核。

## 动画选型和审片记录

准备时一并生成 animation-options.json。目录位于仓库的 styles.json，程序逐一检查 upstream/styles 中的风格元数据和说明，按口播主题检索。available 是可检索数量，missing 列出缺项，groups 提供建议区间及风格，tools 列出比较方向。查到指南不代表已运行。缺少上游风格库仍可生成审片单，不能据此声称已检查所有风格。

在任务的 director/review.json 内，每组独立选版的动画将 animation-options.json 的 template 复制一次到 animations 数组。没有动画则保留空数组。已有旧记录不覆盖。普通包装仍须按原有选图流程。

|字段|填写方法|
|---|---|
|start_ms、end_ms、goal|本片区间和要解释的问题，同一设计覆盖连续多项时可合并|
|reference|同账号参考片、时间点和可见或可听的依据。缺失时记录局限|
|compared|逐个写明五种工具的适用性、实际查阅或测试情况及取舍|
|variants|A、B、C 各填同一个 frame_ms、相对 director 目录的效果图 image、设计 design、风格名 style、动作 action 和拟配声 sound。可增加更多方案|
|choice、user_instruction、reason|选定字母、当次确认原话和采用理由。只有明确要求直接生成时使用 direct 并记录原指令|
|confirmed_style、style_confirmation|每个动画段分别记录采用的风格名和用户确认或明确授权代选的原话。所选版的 style 与 confirmed_style 一致。direct 也要有风格记录|
|renderer、evidence|实际生成与合成工具、实际脚本或工程分轨证据。只有参考时写入 compared|

包装任务同时在 packaging.json 的 style_choice 字符串内记下各段选择。图层 role 使用 mg 或 animation 标识动画。工作站新任务在同步与渲染前检查已登记方案和标识为动画的区间。旧工程和导出已有手工编辑沿用原流程。自定义制作前主动运行同一项检查，最后运行 audit。检查只能验证填报、时间点、图片路径和文件内容是否重复，无法鉴定原帧、判断用户真实意图或确认实际渲染。需人工逐项核实。

工作站根目录下可使用以下命令检查选版。将任务路径换为本片实际目录。

~~~powershell
.\.venv\Scripts\python.exe -c "from pathlib import Path; from animation.director.motion import before_render,load; job=Path(r'outputs/PACK_本片'); before_render(job,load(job/'packaging.json'))"
~~~

仅有本仓库时可继续运行审片和 audit。另一台工作站还需在新建 packaging.json 中设置 animation_review 为 true，并在同步或渲染前调用 animation.director.motion.before_render(job,plan)。保留原有 style_choice 检查和用户手动导出路径。

[工作站入口补丁、集成测试和新增说明](workstation-motion.md)
