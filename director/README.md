# 口播剪辑工作流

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
on_pack_ready(out)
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
