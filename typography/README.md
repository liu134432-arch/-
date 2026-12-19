# 真人口播字幕与选图

## 全片字幕、动效配声与配音复核（2026-12-18 起，工装和家装通用）

按项目包装规范执行全片去字换字体、全库筛查、重点动效逐项配声和解说试听。每处未匹配单列时间与原因。详见[全片复核规则](../../docs/packaging.md)。

每条家装或工装新片，先比较当前实拍画面。给用户看至少三版，等用户选定才做视频。用户当次直接指定跳过时，记录该指示。复用历史设计也要遵守这条规则。

## 制作静态对比

在项目根目录使用已有的本地环境。先根据本片对白和对标画面写 timing.json。示例仅说明字段含义，文字和时间都要按本片调整。

```json
{
  "previewTimes": [0.68, 2.38, 3.36],
  "lines": [[0, 1.98, "老家*自建房*的窗台", 0.39], [2, 3.77, "或者是栏杆的*高度*", 3.02]],
  "heads": [[0, 3.78, "自建房 · 窗台与栏杆", "多高才安全？", "安全"]]
}
```

时间单位为秒。lines 依次填写起止时间、字幕和重音时间，单句用一对星号标出一个重点词。heads 依次填写起止时间、小标题、主标题和主标题内的重点词。主标题不要遮眼。选开场、重点句和数字三个时刻，确认能看到变色后的词。检查画面原有文字和平台按钮区。已有硬字幕先去字，再做全片正文。

```powershell
.\.venv\Scripts\python.exe animation/typography/proof.py "outputs/PACK_任务名" "cache/本片/timing.json"
```

只在任务内生成独立选图文件夹，保留对应时间。A 使用得意黑搭配思源黑体和笔刷，B 用思源宋体搭配细线，C 用思源黑体和色块。按项目需要重做布局或提供其他方案。用户选定后由助手把选择记到 packaging.json 的 style_choice。不能自动填写。

## 动画与声音

选定后再按实际片长与帧率生成动画。render.cjs 的图层输出针对 9:16、60fps，静态预览与动画共用 motion.js。工作目录放在 cache 下一级，包含 frame.html 和 timing.json。每次修改样式或时间先用新的缓存目录，避免复用之前的图层。

```powershell
node animation/typography/render.cjs cache/本片 0 0 4494
```

三个数字分别为样式序号（A 为 0、B 为 1、C 为 2）、开始帧和结束帧（不含）。4494 仅为示例。生成 FFconcat 和透明 PNG。画布 1440×880，上方 600 像素叠在成片顶部，其余 280 像素叠在 1440×2560 画面的 y=1728。其他规格要适配，禁止变更原片帧率。普通 pack.py 的 style_choice 仅做确认检查，字幕动效需要独立合成，不再重复烧录 SRT。

每句话自然进入，重点词在发音时变色，段落与尺寸标注单独处理。提示音按人声和音效的实际电平配平，重点词避免被原声掩盖，鼓点避免抢声。音乐在重音发生时短时减弱。检查合成后的人声、音量、真峰值、字幕和画面，保留音效时间表及原声复核版。

## 来源与许可

- [得意黑](https://github.com/atelier-anchor/smiley-sans) · SmileySans-Oblique.ttf，见 SmileySans-LICENSE.txt。
- [思源黑体](https://github.com/adobe-fonts/source-han-sans) · 简中 Bold、Heavy，见 Sans-LICENSE.txt。
- [思源宋体](https://github.com/adobe-fonts/source-han-serif) · 简中 Heavy，见 Serif-LICENSE.txt。
- [remotion-captions-kit](https://github.com/Fats403/remotion-captions-kit/tree/d4dbfe68ff67f42762a6f9eaa5f291d0bed57ccf) · 上游位于 animation/tools/remotion-captions-kit。参考高亮与回弹方案，在 Canvas 中适配 easeOutCubic 与 easeOutBack，见 CaptionsKit-LICENSE.txt。使用项目的 Playwright Core、本地 Chrome 和 FFmpeg。无须全局安装字体或完整 Remotion。

## 白金字幕选图

timing.json 使用 "family": "serif" 时启用 serif-motion.js。A 为思源宋体 SemiBold 正文搭配 Bold 重点字，B 为站酷小薇配马善政毛笔标题，C 为思源宋体 Bold 配站酷庆科黄油体。另有思源宋体 Medium 可调字重。下载来源及 SHA256 见 more-sources.tsv，许可证见各字体 LICENSE.txt。不要把对标片字幕的相似字形当作已识别原字体。音乐可选，添加时交双版。

## 项目内的免费商用字体目录

根目录「刷新字体库.cmd」执行 font_library.py build。读取原始字体、ZIP、RAR 及内嵌 7z 和分卷，调用本机 UnRAR 与 tar，仅提取字体到 cache，保留来源。按 PostScript 名称、版本及限制类别合并，TTC 按字面拆分。font_tests.py 用本机 Chrome 与 FFmpeg 试载，结果写入 cache/font-index.json。browser 为动效可载入，ffmpeg 为普通字幕可选。标注阿里平台可用的字体单列，不进入抖音选图。使用前核对原包适用范围。预览和样本通过不能保证全部汉字都有字形。

从项目根目录执行以下命令，按实际句子过滤缺字字体。

~~~powershell
.\.venv\Scripts\python.exe animation/typography/font_library.py search "庞门" --text "护栏工厂"
~~~

实际选图时在 timing.json 加入下列可选字段，按需使用。title 为主标题，body 为常规字幕，accent 为重音。未填写的角色保留原样式。proof.py 按实际文字检查缺字，render.cjs 在选图和图层渲染时使用同一份配置。改字体时新建图层工作目录。

~~~json
{"fontChoices":{"A":{"title":"font-f1b19908afdb0bf4","accent":"font-61996afd2b52e92e"},"B":{"title":"font-6d1604e62b6e8d1d","body":"font-4aa596a49b15cc45"},"C":{"title":"font-ec8523db8f8373eb","body":"font-97e5eff6dd208ccb"}}}
~~~

普通 SRT 烧录在确认选图后将 packaging.json 的 caption_font_id 设为通过 ffmpeg 测试的编号并启用 burn_subtitles。空值沿用旧默认。不可和动效正文或画面已有硬字幕重叠。不要在普通烧录中写入字体路径。动效和普通烧录均检查所选文件哈希。

## 口播字幕动效与选音（2026-12-19）

保留原有静态切句与高亮方式。在 timing.json 的 lines 中可按句增加第 5 个字段，使用下表的英文编号。无该字段走原有渲染路径。示例中的时间均为秒，重音应落在本句范围内。预览与渲染共用本地 caption-fx.js。

~~~json
[0.2, 2.3, "先核对*完成面*", 1.1, "bracket"]
~~~

| 编号 | 动作 | 用途参考 | 声音筛选方向 |
|---|---|---|---|
| rise | 柔和上浮 | 人物开场 | 轻气流 |
| wipe | 横向擦入 | 前后对照 | 短扫 |
| type | 打字显现 | 图纸备注 | 短打字组 |
| split | 中间展开 | 矛盾揭示 | 纸张展开 |
| roll | 翻牌入位 | 工期节点 | 翻牌卡扣 |
| stagger | 逐字起落 | 短句节拍 | 连续轻拍 |
| karaoke | 跟读填色 | 原理解释 | 细扫 |
| pill | 滑入底色 | 重点名词 | 短弹音 |
| bracket | 两侧聚焦 | 关键部位 | 对焦锁定 |
| stamp | 落印强调 | 验收结果 | 干落点 |
| line | 手绘划线 | 尺寸读数 | 尺划或笔划 |
| pulse | 重音回弹 | 反问转折 | 轻弹回落 |
| zoom | 推近定格 | 结论落点 | 收束短冲 |
| ticks | 刻度延伸 | 测量位置 | 机械短齿 |
| glint | 高光掠过 | 材质亮点 | 清亮点音 |
| flag | 标签滑出 | 工序提示 | 短拉扣 |

运行工作站的 animation/typography/fx_gallery.py 可在 outputs 独立目录构建本地试听页，依赖工作站索引和已校验的 SFX Kit CC0 WAV。试听页不读取主片、不会选定当次方案。导出字幕图层后，在缓存查看 caption-cues-方案序号.json。该表仅给出候选入点，检查实际发音、重音、出场、同步动作、已有声音和授权，按实际动作完善 director/review.json 及 sfx-plan.json。不要把预览音固定套入成片。

资源参考包括 [剪映专业版](https://www.jianying.com/web/professional)、[Remotion Captions Kit](https://github.com/Fats403/remotion-captions-kit)、[Animated Captions](https://github.com/remotion-dev/animated-captions)。本次新增效果为本地实现，没有复制剪映专属文件或安装其他依赖。OpenFilm 文字条目由 caption-options.json 单独列出，索引覆盖范围与实际可渲染范围分开核对。
