# Surge 图标库交班

[图库总览](README.md) · [现行管理规则](ICON-LIBRARY-MANAGEMENT-RULES.md) · [历史归档](SURGE-ICON-LIBRARY-HANDOFF-ARCHIVE.md) · [数据说明](Workflow-Data/README.md)

## 最近一次发布

<!-- icon-release:start -->
V3.9.2 · [#371](https://github.com/AllanRita/Surge/actions/runs/53061444165) · 数据核对时间 2026-12-31 16:28 PST

运行 ID 53061444165 · [容量报告](Workflow-Data/Capacity-Report.json) · [总订阅](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/All.json)

- 总订阅 27,815 项，仓库可选 PNG 22,135 张，作者原链 5,680 项。126 个兼容文件仅保留旧地址。
- 本轮新增本地地址 17 个，沿用 22,118 个，同一路径版本参数变化 0 个。订阅文件 7,548,008 字节。
- 个人图库实体与历史记录各 21,722 条。Surge 系统图标 6,746 张已计入个人补充。旗帜 270 个来源身份，260 张图片，7 组共用图片，已核对名称和映射。

| 分库 | 可选引用 | 自有图片 | 历史记录 |
|---|---:|---:|---:|
| [Personal-Additions](Personal-Icon-Libraries/Personal-Additions-Icon-Library/Personal-Additions-Icon-Library.json) | 6,754 | 6,754 | 6,754 |
| [Apple-Emoji](Personal-Icon-Libraries/Apple-Series/Current-Icon-Libraries/Apple-Emoji-Icon-Library.json) | 3,542 | 3,282 | 3,282 |
| [Apple-Flags](Personal-Icon-Libraries/Apple-Series/Current-Icon-Libraries/Apple-Flags-Icon-Library.json) | 260 | 260 | 260 |
| [Apple-App-Store](Personal-Icon-Libraries/Apple-Series/Current-Icon-Libraries/Apple-App-Store-Current-Icon-Library.json) | 2,903 | 2,903 | 2,903 |
| [Google-Play](Personal-Icon-Libraries/Google-Series/Current-Icon-Libraries/Google-Play-Current-Icon-Library.json) | 8,523 | 8,523 | 8,523 |
| [Icons8-Flat-Color](Authors-Icon-Libraries/Icons8-Flat-Color-Icon-Library.json) | 413 | 413 | — |

Emoji 复用 Flags 的图片，合计按唯一地址计算。

### 本轮复核与容量

- Apple 近 72 小时检查 5,094/5,094 项，最近一次成功 5,062 项，最近失败 32 项。本轮查询成功 224/226 项。
- [外链报告](Workflow-Data/External-Author-Quality-Report.json)中，订阅内未找到 8 项，低于 160 px 的原链 5,373 项。[Emoji](Workflow-Data/HD-Coverage-Report.json) 待重试 10 项，最近计划日期 2027-01-05。
- Google 新增暂停。历史来源 8,598/12,000。总订阅上限 40,000 项，剩余 12,185 项。
- 总订阅 距 70% 提示线还有 185 项。
- Google 历史来源 距 80% 提示线还有 1,002 项。
- Apple-App-Store-History-Record.json 距 70% 提示线还有 183,482 字节。
- Google-Play-History-Record.json 距 70% 提示线还有 175,600 字节。
<!-- icon-release:end -->

## 维护备注

- 接手时先核对上方运行、主分支和[图标工作流](https://github.com/AllanRita/Surge/actions/workflows/BuildIcons.yml)。只做时间检查的运行不计作新发布。发布提交可从[容量报告提交记录](https://github.com/AllanRita/Surge/commits/main/Icon/Workflow-Data/Capacity-Report.json)追溯。
- 用户只需订阅 [All.json](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/All.json)。已有图片地址不得因目录整理或压缩而更换。客户端缓存量须用设备实测，仓库图片体积无法代替该读数。
- 按现行授权暂停 Google 自动新增，继续维护已入库图标。保留作者原链和失效复核，不做低清图标的高清匹配，不自行替换或删除。
- 继续检查 App Store 历史账本与版本明细的容量。达到分片条件时核对清单、所有分片及来源映射。定时任务是否实际运行以 GitHub 记录为准。
- 本轮文档维护覆盖分库说明、数据用途、交班同步和发布前复核。此前各版本及旧待办均已移至历史归档。自动更新仅可替换上方两个标记之间的内容。
