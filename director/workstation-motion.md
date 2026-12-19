# 工作站动画选型接入

本次同步包括集合目录下的程序、测试和说明，以及工作站目录中与动画选型有关的改动。工作站已接入 on_pack_ready 的上一版可以参考 [入口及集成测试补丁](workstation-motion.patch)。当前工作站已经应用这些改动，无需重复执行。补丁使用 LF 换行，其他工作站可先在根目录执行下列命令检查兼容性。若有本地修改或换行格式不同，请按补丁内容核对相应位置，保留手动修改。

~~~powershell
git apply --check animation/director/workstation-motion.patch
~~~

检查通过后才可在待升级的工作站使用 git apply 应用补丁。工作站说明的新增段落列在下方。任务输入和本机配置不随仓库分发。

## AGENTS.override.md

### 动画选型与制作（2026-12-19）

凡涉及动画、蒙版、贴画或图解，先说明要让观众看懂的具体问题，按 animation/director/SKILL.md 和 README.md 执行。读本片 director/animation-options.json，检索完整风格库（现有 99 种），核对候选原文和同账号对标。逐项比较 Lemo、Charles、OpenCode、OpenFilm 和自定义方案，实拍足够就保留。不可只凭关键词或分数选型，也不默认用 Canvas。工具、指南或风格缺失时如实记录。

按独立选版的段落分别展示本片同一时间点的 A/B/C 三版静帧，演示方式和构图须有实质区别。标明动画动作、拟配音效、标题字幕、字体、重音和配色。等待用户确认，再生成对应视频。开场选择不代替讲解段选择。只有本次明确要求直接生成才可跳过选图。将选择写入 packaging.json 的 style_choice 和 director/review.json 的 animations。自定义制作也执行同一流程。交付前分别写清参考指南、实际制作工具、选用及舍弃原因、证据、配声与复核结果。

## docs/packaging.md

### 动画先选型，再制作（2026-12-19）

原有 review-notes 的两个方向仅供初筛。打开任务 director/审片单.md 和 director/animation-options.json，按[动画选型流程](../animation/director/SKILL.md)逐段对比完整风格库与五种工具。实拍、空镜能说清时可不做动画。需要动画的独立段落各做三版同帧图，用户选定前不生成视频。开场与讲解分别选版，用户当次明确要求直接生成时记录原指令。保留当前字幕、音效、原声及分轨规范。

按[记录说明](../animation/director/README.md)填写 director/review.json 和 packaging.json。新任务的同步和渲染入口核对已登记动画和标有 mg 或 animation 的图层。自定义渲染前也要核对选版。交付前执行 audit，实际效果仍需逐段复看复听。

## docs/剪辑工具联动.md

### 动画选型与制作证据（2026-12-19）

本机包装准备会在 director/animation-options.json 写入可用风格、缺项、候选方向、工具路径和选型记录模板。核实所有候选的 STYLE.md，用同账号实片的镜头和声音判断是否适用。比较 Lemo 的风格、Charles 的分镜与事实核对、OpenCode 的镜头设计、OpenFilm 的原生实现及自定义绘制，也考虑只留实拍。比较准确性、对标匹配、口播同步、可编辑性和成本。缺少指南、工具不适用或没有运行都要明确标注。

按[动画选型流程](../animation/director/SKILL.md)制作同帧三版静态对比。分段选定后再制作，记录用户确认、备选与舍弃原因。区分查阅指南、参与设计、实际渲染和桌面合成。实际渲染须留脚本、工程图层或输出记录，不能把检索列为使用。结合本片的音效记录核对入点和缺项。
