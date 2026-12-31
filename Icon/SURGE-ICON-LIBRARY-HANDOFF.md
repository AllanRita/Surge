# Surge 图标库 — 当前交班（V3.9.1）

仓库 AllanRita/Surge · main。永久规则：[ICON-LIBRARY-MANAGEMENT-RULES.md](ICON-LIBRARY-MANAGEMENT-RULES.md)。统计：[README](README.md)。此前交班完整移入[历史归档](SURGE-ICON-LIBRARY-HANDOFF-ARCHIVE.md)，不得执行过时指令或安全绕过。

## Surge17 · V3.9.1 已发布并回读验收

2026-12-31 05:09 PST，[#364](https://github.com/AllanRita/Surge/actions/runs/52969281902) 的检查、构建、发布均成功，59 项回归测试通过。[修复提交](https://github.com/AllanRita/Surge/commit/63a441460b6261cdd4b42aecb0c8224a36a1c76c) · [发布提交](https://github.com/AllanRita/Surge/commit/d209bedeab16b01902c0576fa05fb41543ad7d37)。

- 唯一订阅 [All.json](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/All.json) 回读得到 27,768 个不同地址，目录 7,531,866 字节。仓库托管的可选 PNG 共 22,088 张、1,356,152,468 字节，另有 5,680 条作者原链。#359 的 27,747 个地址全部保留，历史目录进入订阅的条目为零。客户端缓存大小与加载时机由客户端决定。
- 对照 #363，22,087 个沿用的本地地址未改动，新收 1 张 App Store 图标。构建、发布均验证 126 对 Icons8 图片。分库恢复到 413 项。目录中 539 个文件的 Git 摘要均与 #363 一致，其中 126 个旧地址额外占用 1,249,929 字节，仅兼容旧引用。[旧名称快照](https://github.com/AllanRita/Surge/blob/3ac987d4fe7be591abec89227b5a136aed3ac2bc/Icon/Authors-Icon-Libraries/Icons8-Flat-Color-Icon-Library.json)与[映射](Workflow-Data/Icons8-Compatibility.json)可供追溯。
- 个人系列实体与历史记录均为 21,675。Apple App Store 2,856、Emoji 独有 3,282、Flags 260、Google Play 8,523、个人补充 6,754（含 Surge 系统 6,746）。Emoji 的 3,542 个可选引用已含 Flags。270 个旗帜身份全部通过搜索名称校验。
- 继续观察总订阅距 70% 提示线剩 232 项，Google 历史 8,598/12,000。Apple 最近 72 小时全量检查覆盖 5,024 项，最近成功 4,994 项，30 项继续按原机制重试。本轮 151 项全部成功。Google 继续暂停新增，低清匹配继续排除。工作流按实际发布记录核对，不将仅检查的绿色运行计为发布。

## Surge17 · V3.9.0 已发布

[#360](https://github.com/AllanRita/Surge/actions/runs/52917446461) 通过 57 项测试，发布 27,751 项，保留 #359 的 22,067 个本地图片地址。紧凑目录为 7,525,894 字节，新旧 PNG 合计无损节省 594,377 字节。#361、#362 通过时间检查后跳过构建和发布。

[#363](https://github.com/AllanRita/Surge/actions/runs/52951359912) 发布 27,893 项，Apple 新增 16 项。Icons8 旧算法按压缩后的文件摘要比较，误收了 126 张重压前的相同图。已追溯至 #359 的原始文件，修复不删除图片、不改变总订阅地址。

## Surge17 · V3.8.9 已发布，调度和轮询覆盖持续观察

2026-12-28 04:18 PST，[#327](https://github.com/AllanRita/Surge/actions/runs/52291815321) 的检查、构建、发布均成功。维护提交 [de7aa223](https://github.com/AllanRita/Surge/commit/de7aa22341e132cb9307a4ecbe25621ecf3dd074)，发布提交 [fd3d120a](https://github.com/AllanRita/Surge/commit/fd3d120a139e4a18d2928ee7eb4b5903eb0be97d)。本地和线上各 46 项测试通过。发布端完整文件树校验、异常阈值、防覆盖、永久删除保护、图片及历史映射检查通过。发布变更仅涉及 Icon 下 16 个文件，未修改 Rule 或配置。

| 验收项 | [#326](https://github.com/AllanRita/Surge/actions/runs/52273954602) | #327 |
|---|---:|---:|
| 工作流总耗时 | 21 分 11 秒 | 9 分 35 秒 |
| 图标索引构建步骤 | 18 分 43 秒 | 4 分 45 秒 |
| Apple 地区应用查询数 | 257 | 108 |
| Apple HTTP 请求数 | 257 | 18 |
| 传输包字节 | 9,792,719 | 5,572,547 |
| 订阅 URL | 27,635 | 27,635 |
| Apple 历史版本 | 9,486 | 9,493 |

- 调度。#324 至 #326 都成功发布。#326 由独立备用调度补跑，与 #325 的实际发布间隔 13,910 秒。#327 报告已核实该间隔。原有 :17、:47 和独立 3 小时保护保留，新增 :32 仅在报告超过或等于 90 分钟时构建。两个自动化复核均启用。#327 由 push 触发，实际定时补查仍待观察 release_trigger.source 为 recovery 的发布或仅检查的运行摘要。
- 效率。#327 同地区分组 17 次，单查 1 次，查询共 59.29 秒，107 项成功。Movie Box Drama Show (NG) 缺结果，保留缓存。两轮查询量及网络耗时不同。固定 #326 的 257 项、6 个失败和历史数据离线回放，模拟 53 次请求，4,858 项缓存及 9,486 个历史版本与原发布相同。
- 覆盖。4,858 项登记中近 72 小时查过 847 项，其中 838 项最近一次成功。9 项待重试均保留原缓存，未轮询 4,011 项。未出现未查询却改变缓存的情况。72 小时整轮覆盖还需实际运行验证。7 条新增来源版本与原图摘要逐一相同，复用既有 PNG。无新增订阅、丢失旧版本或名称变化。
- 容量。总订阅 27,635/40,000，距 70% 还有 365。滚动估计 2027-01-03 UTC 达到关注线。Apple 实体历史文件预计 2027-01-04 UTC 接近自动分片线。日期随增速变化，只按实测执行。Google 历史来源 8,598/12,000，历史文件距 70% 还有 175,600 字节。Google 新增仍暂停，登记文件不变，9,344 条候选维持 16 片。容量提前提示见 [capacity_watchlist](Workflow-Data/Capacity-Report.json)。
- 完整性。逐项比对 27,635 个 URL 与名称，全部保留。14,788 个版本链接保持稳定。21,955 个本地 PNG 无重复，五库实体及历史映射各 21,542，另有 Icons8 413。App Store 2,723 个全部通过圆角检查，总订阅、分库、索引和历史记录一致，原有摘要、尺寸、首次时间及来源均保留。旗帜 270 个来源身份，260 个实体，7 组共享，名称与映射校验通过。5,680 个作者外链保留，8 个失效原链当日跳过，5 个候选检查结果复用。低清匹配继续排除，10 个 Emoji 等待 2027-01-05 重试。Surge 设备缓存仍待实机验证。

## Surge17 · V3.8.8 已发布并验收

2026-12-27 17:04 PST 完成 [#322](https://github.com/AllanRita/Surge/actions/runs/52196815314) 和 [#323](https://github.com/AllanRita/Surge/actions/runs/52198246482)，两轮 Build、Publish 均成功。维护提交 [c36fb2f6](https://github.com/AllanRita/Surge/commit/c36fb2f6300edd32cb1a470a7fc2e871765877e5)，首次发布 [fc44bbdb](https://github.com/AllanRita/Surge/commit/fc44bbdb80439fc4a94c81f01535c04cbf98fbb3)，主名称校正 [45443400](https://github.com/AllanRita/Surge/commit/454434003d022a14c4d5ebab2d1074bb0fc32b22)，最终发布 [224c828f](https://github.com/AllanRita/Surge/commit/224c828fd4960ec948afb323d66658aa1a8f9edb)，最新回归测试 35 项通过。

- A1 异常监测和独立备用调度均恢复启用，复核状态均为 active。保留原有小时计划、告警去重、3 小时补调度条件和所有保护。本次未触发备用补跑。
- A2 Apple 登记 4,832/10,000，历史版本 9,405/20,000。实体账本与版本明细仍低于单文件容量的 70%，未实际拆分。已用 #320 两份完整文件分别测试 4 片拆分及还原，数据一致。达到阈值后由工作流自动启用，主路径保留为清单。Google 新增仍暂停，历史来源 8,598/12,000，账本距 70% 尚余 175,600 字节。
- A3 两轮 Apple 实际查询 66 和 60 个地区应用，轮询状态保留 126 项，重复 0。腾讯视频和 HotShort 各有一次查询未成功，均保留已有缓存等待重试。保留 3.2 秒间隔，按最近检查时间和结果安排轮询，实际覆盖周期继续观察。
- A4 #320、#322、#323 工作流总耗时依次为 21 分 29 秒、9 分 13 秒、10 分 04 秒。上传包依次为 1,342,823,912、7,625,433、7,362,249 字节。后两轮仅传输 1、0 个 PNG。发布端重组后的完整 Icon 文件树均与构建一致，防覆盖、异常阈值和永久删除保护保持开启。
- A5 修正负数日志，8,773 条当前与历史输入共用 4,912 个唯一来源，重复引用 3,861 条，不代表重复 PNG。共享 Emoji 旗帜引用单列。发布时钟核对成功的 Publish 完成时间，#323 记录的前两次实际发布相隔 3,727 秒。
- A6 四库路径保护通过。#323 相对 #322 的 14,768 个版本化 PNG 链接全部稳定。#322 与 #320 对比发现 251 个主名称或历史编号受轮询顺序影响，#323 已按同路径同摘要的 #320 记录恢复。主名称不再随轮询顺序变动。仅 PinVela、Skyscanner 和 YouTube Studio 新增 IN 别名。核对原 2,702 条 App Store 记录的摘要、尺寸、首次抓取、首次登记和历史来源，无遗漏或变动。当前 2,703 个 App Store 图标的总订阅、分库、索引及历史选择链接和名称一致。

### 当前库存与后续观察

总订阅 27,615 个唯一 URL。相对 #320，原 27,614 个 URL、21,934 个 PNG 路径及 Git 对象全部保留。新增 FRND (IN)。本地 PNG 21,935，含个人补充 6,754、App Store 2,703、Emoji 独占 3,282、Flags 260、Google Play 8,523、Icons8 413。五库实体与历史各 21,522，未映射、缺失、重复、孤立图像均为 0。旗帜 270 个身份、260 个实体、7 组共享，名称及历史映射通过。

作者外链 5,680。8 条失效原链在 #322 跨日重查，#323 同日跳过并复用 5 条候选结果。继续保留原链接，按用户要求排除低清高清匹配。10 个 Emoji 待 2027-01-05 到期重试。总订阅距 70% 还有 385 条，继续观察。图标缓存刷新效果尚未在 Surge 客户端实测。

## Surge17 · V3.8.7 已发布并验收

2026-12-27 15:49 PST [#320](https://github.com/AllanRita/Surge/actions/runs/52188113149) 构建及发布成功。[维护提交 7309efa1](https://github.com/AllanRita/Surge/commit/7309efa1f1966698216d8131f104857ebf328556)，[发布提交 d2bb87b4](https://github.com/AllanRita/Surge/commit/d2bb87b47b431c1b5a63d7a7d3151433e06ec458)。26 项本地与线上测试通过。#319 仅检查新鲜度。

- #313、#314、#316、#318 曾在同一 UTC 日重复请求 8 条失效原链。#320 跳过全部 8 条，5 个候选结果复用，原链检查时间与失败天数未变。常规 HEAD 轮检 180 条。次日重新入队已用实际记录模拟通过，后续按 UTC 日复核 [daily_checks](Workflow-Data/External-Author-Quality-Report.json)。
- 主分支对比 #318，所有 27,613 个 URL 和 21,933 个 PNG 文件路径及 Git 对象保留。新增 Koupon (US)。当前唯一订阅 27,614 项，本地 PNG 21,934，外链 5,680。14,766 个已有版本链接未变。App Store 2,702 全部通过圆角检查。Flags 270 身份、260 实体、7 组共享，名称与映射通过。五库历史与实体各 21,521，另有 Icons8 413。未映射、重复图片、缺文件、未引用 PNG 均为 0。异常阈值、防覆盖、永久删除、图片与历史验证保持生效。
- Apple 历史版本 9,400/14,000，距 70% 还有 400，距 80% 还有 1,800。Google 维持暂停新增。10 个 Emoji 仍按 2027-01-05 计划重试。低清匹配继续排除，客户端缓存仍待实机验证。

### 失效外链核查

8 条原链仍在总订阅。上游删除前一版 PNG 的原始尺寸均未达到 160px。下列提交仅供追溯，不恢复或放大。

| 原文件 | 删除前尺寸 | 上游删除提交 |
|---|---|---|
| Whatsapp.png | 108×108 | [e2862925](https://github.com/Semporia/Hand-Painted-icon/commit/e2862925e4986a51387fe5d1adf916193c5b5460) |
| ChatGPT-green.png | 108×108 | [17ed6cff](https://github.com/lige47/lige_icon/commit/17ed6cff724920cd038f9743b2d1a07dc8c667b2) |
| Japan.png | 108×108 | [83261964](https://github.com/lige47/lige_icon/commit/832619643e5dc813c623726239ae9ca0e5b06ac7) |
| SaturDay.png | 144×144 | [e0c0c89e](https://github.com/lige47/lige_icon/commit/e0c0c89e9dff8dd90c796045ebe3237c6b73d770) |
| SaturDay(1).png | 144×144 | [27942947](https://github.com/lige47/lige_icon/commit/27942947383ef6f4159134b917baad5a4c6e853d) |
| SaturDay(2).png | 144×144 | [7e5e9c1e](https://github.com/lige47/lige_icon/commit/7e5e9c1e8f26a6d3c9a9040618a3bdcdc7f8aea5) |
| naiu.png | 144×144 | [310deaaa](https://github.com/lige47/lige_icon/commit/310deaaa8da884643a080cbb4d8ce5020afb139e) |
| naiu(1).png | 144×144 | [47ab121e](https://github.com/lige47/lige_icon/commit/47ab121e42d6bbfd43815463f201972fba7ab1f4) |

### 追溯 Surge16 提出的 6 个 App Store 旧地址

按相邻实际发布的完整 App Store 图库逐条比较。以下 6 个 PNG 在换址前后摘要一致，旧文件已不在 #318 主分支。固定旧链接时可按下表重选。V3.8.6 起检查同一内容的路径稳定性，未复制或恢复旧文件。

| 换址批次 | 图标 | 旧文件名前缀 | 当前 PNG |
|---|---|---|---|
| #313 | SmartHome (MSmartHome) | c0750161ed6e | [0ef2d3288b44](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/Personal-Icon-Libraries/Apple-Series/Local-Icon-Assets/Apple-App-Store-Assets/0ef2d3288b44498164fda2fe759f0f6b3330a1b391777c3a8d8f5fe94541dff7.png?v=4f4e4a370a411aaaebafd6c50a882a8fdabbc4cbcaff8ea40150345a6584b75d) |
| #314 | Anywheel - Bike sharing (SG) | b9ebe9ab59f0 | [1e7c0df00484](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/Personal-Icon-Libraries/Apple-Series/Local-Icon-Assets/Apple-App-Store-Assets/1e7c0df00484edb41832065518095176bc4bb946db7fde22139c2210713365b2.png?v=4f2387eee4916097b2fd9e872e2dd564a5e6b79b7f2d5405195dcda05ae56909) |
| #314 | Faras (KE) | ec20fa721485 | [85ce39d59e10](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/Personal-Icon-Libraries/Apple-Series/Local-Icon-Assets/Apple-App-Store-Assets/85ce39d59e10b983ea96df13e5c787466ab33589204ae267eee9d9772b160726.png?v=9d9793c30bad2f085cf0f17e4aab055e55b9dc8e14e408c8e74767e4b03efd66) |
| #314 | MyUMobile (MY) | 68e77549a8a9 | [010a51464354](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/Personal-Icon-Libraries/Apple-Series/Local-Icon-Assets/Apple-App-Store-Assets/010a514643544279d645ca8a346ee0a94db6e0cac8a5657df8e96952db9fde48.png?v=83152d46320e5955f3bb801ae7fc7151d91ffd865d5277b89fcc0bdc0295f6c4) |
| #314 | النهدي - Nahdi (SA) | c2539174b1ae | [28f6eafe7273](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/Personal-Icon-Libraries/Apple-Series/Local-Icon-Assets/Apple-App-Store-Assets/28f6eafe72739009473b0bfbe27f7c5c45a8f351ce5d0bf051b8faacc3161e8e.png?v=9c29703bcf6d27c8c3d94df14ef88fea0ac2826257a7239c821bb87bfea7a5c9) |
| #316 | PayLater: Split Your Payments (QA) | 74877c53e501 | [30597df7e281](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/Personal-Icon-Libraries/Apple-Series/Local-Icon-Assets/Apple-App-Store-Assets/30597df7e2814f5c2bba960e7c4e7f5c362cb30424d30103abe6d8d5d6eb9be8.png?v=8c87c100e8381d8f92030cf2a436e8dd68608b49ad52356301e3f488ccca483e) |

## Surge17 · V3.8.6 已发布并核验

2026-12-27 15:15 PST [#318](https://github.com/AllanRita/Surge/actions/runs/52184002690) 构建和发布均成功。维护提交 [194d8f41](https://github.com/AllanRita/Surge/commit/194d8f41735dddc0a2aba73a5a8331519695edb6)，发布提交 [17dcdec7](https://github.com/AllanRita/Surge/commit/17dcdec70c95c7253a1dca33bb7f09f011784aab)。本地与线上各通过 22 项测试。

- App Store 相同 PNG 去重优先保留已发布路径，若同一摘要换址则拦截。PayLater 旧换址样本回放通过。既往已退出的 74877c53… 未恢复，固定该地址时需重选现有 PayLater 图标。未在 Surge 设备验证缓存。
- 对比 #316 与 #318 的完整 All.json 和 Icon 文件树。原 27,605 个地址全部保留，新增 8 个 App Store 图标，现有 27,613 个唯一 URL。原 14,758 条版本链接无变更，原 21,925 个 PNG 路径及 Git 对象未变。当前 21,933 个 PNG 均被引用，没有缺失、孤立或字节重复。另有作者外链 5,680 条。
- 五个自有图库本地实体与历史各 21,520，未映射 0。个人补充 6,754，App Store 2,701 全部圆角通过，Emoji 独占 3,282，Flags 270 个身份对应 260 个实体、7 组共享，名称和映射通过，Google Play 8,523。另有 Icons8 本地 413。异常阈值、防覆盖、完整性和永久删除保护保持开启。
- 字节增速以 #300 完成迁移后为基线，Google 和个人补充历史账本均为零增长。Google 历史来源 8,598/12,000，历史账本距 70% 还有 175,600 字节，维持暂停新增、保留 9,344 候选及 16 分片。Apple 登记 4,828/7,500，历史版本 9,382/14,000。下一轮关注 Apple 历史版本距 70% 余量 418，报告按当前增速估计 2027-01-02 达 80%，以实测为准。
- 作者外链 8 条失效，5 个候选不足 160px、3 个缺失，继续保留和复核。网络未验证 0。按用户要求不做低清匹配优化。10 个 Emoji 仍在冷却，2027-01-05 按原计划重试。总订阅、Rule/ 和用户配置未改动路径。

## Surge16 · V3.8.5 已发布并核验

[#313](https://github.com/AllanRita/Surge/actions/runs/52096879588) 首次发布成功。[#316](https://github.com/AllanRita/Surge/actions/runs/52157742755) 发布 c25ed4cb，All.json 27,605 个唯一 URL，五库本地 PNG 与历史各 21,512，未映射 0。App Store 圆角 2,693，Flags 270 个身份对应 260 个实体。8 条失效链接仍保留，网络未验证 0。#317 新鲜度检查跳过。对比 #314 与 #316，PayLater (QA) 的同一 PNG（8c87c100…）由 74877c53… 切换为 30597df7…，已发布的旧链接没有自动恢复。

Apple 登记及历史版本上限调整为 7500、14000。Google 历史 8598 条已占 8632439 字节，保留 12000 上限和暂停新增，扩容前先评估分片。保留单文件 12 MiB 和 90% 自动限流。检查各库距预警、临界的余量。
6 个含中文文件名的地址仅在请求时编码。8 个失效原链按不同日期累计失败天数，保留原订阅，现有候选 5 个不足 160px、3 个缺失。用户排除低清高清匹配优化。Emoji 按原冷却到期补抓，报告列出到期前后净变化。版本 URL 与上一发布对比仅验证仓库，Surge 客户端刷新待实机验证。

## V3.8.4 A1 目录统一（已发布并验收）

2026-12-25 17:12 PST [#300](https://github.com/AllanRita/Surge/actions/runs/51872739424) 发布 776eb2cf。迁移 14,653 个 PNG，原文件字节、摘要、首次登记和抓取时间均一致。新收录 App Store 7 个。现有 App Store 2,595、Emoji 3,282、Flags 260、Google Play 8,523 个独立实体。所有分库、索引和历史版本 URL 对齐，总订阅 27,507，其他原有链接未丢失。

Apple 与 Google 的实体图标按子库存放在 Local-Icon-Assets/ 下。Current-Icon-Libraries/ 仅保留 JSON。保留缓存版本、原始文件名、来源及历史时间。旧 PNG 直链需更新，总订阅不变。

## V3.8.3 个人补充图库分目录（验收通过）

2026-12-23 21:00 PST [#285](https://github.com/AllanRita/Surge/actions/runs/51510806861) 发布 f3d446be。6,746 个系统 PNG 新旧字节一致，8 个其他个人图标原路径保留。个人图库及历史各 6,754 条，逐个核对摘要、名称、首次抓取与登记时间、订阅路径，异常 0。固定旧 PNG 地址的策略需改用新地址。

Surge-System-Assets/ 仅存放登记的 Surge 系统图标。Local-Icon-Assets/ 保留其他个人图标。两目录共用原有个人补充图库、历史记录和总订阅。

## V3.8.2 迁移（已发布并核对主分支）

- 2026-12-23 20:31 PST [#284](https://github.com/AllanRita/Surge/actions/runs/51506453568) 构建及发布成功，发布提交 a3c58b81。13 项回归测试通过。All.json 27,330，个人补充图库及历史各 6,754，含 6,746 个 Surge 系统 PNG。新旧字节比对通过，逐项核对原始名称、历史来源、本地摘要、分库和总订阅，遗漏与旧图库残留均为 0。全库本地实体与历史对应 21,237。
- 版本链接核对通过，Google Play 8,523、Flags 260、Emoji 3,542（含共享旗帜 260）、App Store 2,418，摘要不匹配 0。Google 暂停新增。未在用户设备验证刷新效果。

Google Play、Apple Flags、Emoji 按最终 PNG SHA-256 版本化。Emoji 引用旗帜时共用同一链接。Surge 系统图标从 Icons8 转入个人补充图库，保留每个原始文件名、名称、摘要及历史映射。旧地址固定引用需重新选图。总订阅不变。

## V3.8.1 优化实施记录（已发布，待 Surge 实机验收）

- 2026-12-23 19:24 PST [#283](https://github.com/AllanRita/Surge/actions/runs/51496707996) 构建、发布成功，提交 f8fa486ec4acc78fb92682c44925b18c28fb2c71。主分支 All.json 27,322，Apple App Store 2,410 个版本 URL 与分库、索引和历史摘要逐条一致，原 2,409 个摘要未变。多邻国两款已版本化。全库本地实体与历史 14,483 一一对应。下一轮正常发布再核对相同摘要的 URL 稳定性。
- 作者外链检查 406 条，原网络未验证 150 条中 59 条确认低清，剩 91 条未验证。失效 8 条，低于 160px 共 5,290 条，同作者同文件名高清候选 0。未删除、替换或放大。Google 历史 8,598/12,000，暂停新增。Apple 登记 4,177/6,000，距 70% 还有 23 条。10 个 Emoji 均未到重试日（2027-01-05）。

- A1 以最终 PNG 摘要生成 ?v= 版本，写出时覆盖总订阅、分库、索引与历史可选 URL，读入还原路径。以实际发布报告 app_store_versioned_urls 及 Surge 缓存设备显示为准，未验证前不宣称缓存已解决。
- A2–A4 优先复核最多 180 条异常外链，保留原有轮检。作者质量报告 hd_review 只列同作者同文件名且尺寸达标的候选，不能自动替换。
- A5–A6 容量报告新增 until_watch，距 70% 不超过 100 条时提前提醒。Google 暂停新增，暂不扩大上限。
- A7 报告 emoji_retry 记录待重试、到期数与最近日期，沿用原冷却与到期补抓。

## 上轮状态与优化清单（2026-12-23 17:27 PST）

- [#281](https://github.com/AllanRita/Surge/actions/runs/51477261799) 完成构建并发布 ac7009458。总订阅 27,321/40,000，本地实体与历史记录一一对应 14,482。Apple App Store 2,409 项通过透明边缘校验。[#282](https://github.com/AllanRita/Surge/actions/runs/51482542982) 通过新鲜度检查，距发布不足 20 分钟，跳过构建和发布。当前定时检查为每小时 :17 和 :47，分别要求距上次发布至少 20 和 50 分钟。
- **优先待实施｜Apple App Store 图标 URL 版本化**。Surge 搜索 Duolingo 时橙色历史版和绿色当前版显示直角，仓库 PNG 四角透明。旧缓存是待验证的可能原因。范围为 App Store 当前可选图标及保留的历史版本，唯一订阅入口 Icon/All.json 保持不变，其他系列及作者链接保持原样。
  - 根据圆角处理后的最终 PNG 字节计算 SHA-256，作为图标 URL 版本。先验证 Surge 是否区分查询参数，若忽略参数则评估内容寻址文件路径。相同内容跨构建保持 URL 稳定，图像变更时仅更新对应条目。保留旧链接可用性。
  - 同步检查分库、总订阅、索引、历史记录与本地路径映射。验证内容摘要、去重、删除保护、防覆盖及容量阈值。上线前评估首次全量缓存刷新。
  - 验收时在原有缓存设备上刷新原订阅，核查两款多邻国缩略图和策略组实际显示。分别记录新选图与既有策略的结果，排查固定旧 URL。再运行无图像变化的构建确认 URL 稳定。仓库透明度通过不能代替实机验收。
- **作者外链复核**。累计 8 条未找到、150 条网络未验证、5,231 条小于 160px。先重试失效和未验证项，再核对低清替代来源，保留原作者链接，不批量删除。
- **容量监测**。Google 历史 8,598/12,000 已进入观察区，维持暂停新增。Apple 登记 4,172/6,000，关注 70% 提醒。评估增长后再决定扩容。
- **Emoji 重试**。10 个变体返回 404，按重试表冷却至 2027-01-05，届时复核。

以下为 V3.7.1 历史交班，状态与计划以本节和最新工作流为准。

## 上次已验收（#207 / 49054127043）
- Build、Publish 均成功；发布提交 8dadaedbd5b50895f067603b8201d3e685257ca3。All.json 25,638；个人补充 8、Apple App Store 1,640、Emoji 3,282、Flags 260、Google 7,609；本地实体及历史各 12,799，可选引用 13,059，未映射 0。七个地图命名 7/7、Apple Flags 270 逻辑身份/260 实体、Apple 圆角、完整性、永久删除、异常阈值、覆盖安全门 PASS。
- Apple 登记扩容为 6000；2,766/6000，历史版本 4,080/12,000；自动发现恢复。Google 历史 7,679/10,000，候选 9,259，候选文件 8,517,016 字节；连续 #205–207 三轮各 1200 官方验证、0 通过。抽查明确存在 artwork_match_pending（已有官方标题和开发者但未识别官方图标）；全量失败分布需以新报告为准。
- 外链 5,680，600 已检测（298通过、298低清或无效、4未验证），5,080 尚未检测。10 个 Emoji 变体冷却至 2026-12-26；Flags 未验证 0。规则集 #96 成功独立发布；不修改 Rule/。
- 七个区域原创地图及 ADN 保持现有文件/URL；用户明确删除的 15 枚旧设计禁止恢复；唯一订阅不变。Apple/Google 分开，历史记录 metadata-only；原规则及来源、许可要求不变。

## 本轮 V3.7.1 协调修改（待实际 Build + Publish 验收）
- A1 Google：新增官方图标可信标记/结构化元数据解析、CDN 变体标准化、地区重试、分类诊断、限时/熔断、指数冷却。官方包名/标题/开发者/实际 PNG 及永久删除保护不降低；零匹配可能仍因上游限制，必须核对新日志。
- A2 作者外链：存量每轮 240、新链 200，本轮验证才准入；已存在外链不擅自删除，低清和失效待核实替代，不声称全量完成。
- A3 Google 历史 12,000；候选固定 16 片，原清单升级为 schema v2，迁移前后旧候选 identity 集合不丢失，每片 SHA-256/数量校验，分片 80% 字节限流，其他全局 70/80/90% 警报、40000 总订阅、12MiB 单文件保持。
- A4 保留每小时 :17 GitHub cron、不增重复构建；容量报告记录发布间隔/运行ID，3 小时未发布警告；独立只读监测以实际配置为准。
- A5 修正旧登记上限、更新规则、归档旧交班。
- A6 Emoji 冷却计划不变。
- A7 新独立维护模块、回归测试、工作流输入与防覆盖范围同步；继续执行既有全量图片/历史/安全校验。未大规模重构稳定图标逻辑。仅一次协调提交，等待工作流实际结果，不宣称已验收。
