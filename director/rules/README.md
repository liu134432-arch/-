# 剪辑工作站规则与执行入口

[护栏视频剪辑总控](../../video-control/SKILL.md) · [工作站调用目录](剪辑总控.md)

2026 年 12 月 21 日更新。先读[剪辑工作流总清单](../剪辑工作流总清单.md)和[当前项目指令](项目指令.md)。以下为工作站现行规则的仓库副本。工作站地址和文件路径按项目根目录理解。本次明确选择优先，单片例外不跨任务沿用。

## 使用顺序

| 什么时候 | 查阅内容 |
|---|---|
| 已剪好的工装、家装或投流视频 | [包装手册](packaging.md) · [账号风格](style-guide.md) · [工具联动与工程保护](剪辑工具联动.md) |
| 对标和选镜 | [参考分析](reference-style.md) · [工厂空镜](factory-broll.md) · [工装开场声音](工装开场音效对标.md) |
| 设计和选版 | [剪辑判断](../SKILL.md) · [动画选型及复核](../README.md) · [字幕动作](../../typography/README.md) |
| 配音、配声和双版交付 | [默认配音](默认配音.md) · [声音资源](../../sound/README.md) · [转场](../../transitions/README.md) · [双版规则](剪辑工具联动.md) |
| 仅限明确要求从原始素材剪辑时 | [粗剪范围](rough-cut.md) · [原片粗剪说明](phase1.md) |

- 新片先做同帧 A/B/C。每个独立动画段都要确认生成风格，不能根据开场选择猜测其他段落。明确选择绑定风格的方案可一次确认。
- 可以按内容选用有授权的配乐。加音乐后交付画面相同的两版，只去掉新增配乐，保留对白、旁白和音效。源片已混入音乐时单独说明。
- 封面按 3:4 设计，既要对应本片，也要和同账号同系列已确认封面并排检查。不同账号分开处理。
- 实际制作需看原片、对标和试听。查索引、读指南或运行测试不能代替逐片复核。

## 工作站程序对应关系

当前本机已应用，无需重复打补丁。仓库提供集合流程和规则，不含整套工作站运行环境。另一台有相同旧版工作站的电脑，可先核对 [上次接入说明](../workstation-motion.md)，再从工作站根目录对本次 [包装、封面、字幕和双版导出补丁](workstation-finishing.patch) 执行兼容性检查。

~~~powershell
git apply --check animation/director/rules/workstation-finishing.patch
~~~

补丁基于上一版已接入动画选型的工作站，使用 LF 换行。不同版本先按文件比较并保留手改。字幕渲染依赖工作站已有的本机字体、Chrome、Playwright Core 以及 [Remotion Captions Kit 固定版本](https://github.com/Fats403/remotion-captions-kit/tree/d4dbfe68ff67f42762a6f9eaa5f291d0bed57ccf)。本地试听页生成器依赖已校验的 SFX Kit 音频与本机索引。仓库不包含客户素材、成片、参考声音、音效文件、字体二进制、私有配置、缓存和日志。

## 2026 年 12 月 21 日 · 剪辑总控

在原有工作站执行入口基础上，先读取项目总控，再按任务调用对标、空镜、动画、配声、封面与复核规则。仅明确要求长期保留的反馈进入本机偏好历史。单片反馈、个人设置和历史数据不随仓库分发。

- [工作站增量补丁](workstation-control.patch)包含偏好管理程序、隔离测试和包装入口调用。已完成前一版工作站接入但尚未升级时，先在工作站根目录运行 `git apply --check animation/director/rules/workstation-control.patch`。已接入的工作站不重复应用。合并项目指令与手册时保留现有自定义配置。
- 项目目录登记使用 `video-control/SKILL.md` 和 `video-control/agents/openai.yaml`，分别对应工作站根目录下的 `.agents/skills/manage-fence-video/SKILL.md` 和 `.agents/skills/manage-fence-video/agents/openai.yaml`。已有不同内容时先核对，不覆盖。只分发这两个文件不能独立运行全部剪辑依赖。
- 在工作站运行 `python speech/test_video_control.py` 验证账号隔离、撤回和新任务记录。运行 `python speech/video_control.py show 工装` 查看本机有效偏好，不会启动剪辑或创建空偏好库。
