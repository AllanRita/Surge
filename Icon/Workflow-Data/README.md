# 图标工作流数据

[总览](../README.md) · [交班](../SURGE-ICON-LIBRARY-HANDOFF.md) · [唯一订阅 All.json](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/All.json)

此目录保存构建状态和检查结果。查看最新发布时，先用容量报告的 `run_id` 找到工作流并核对发布步骤。仅检查的运行会保留上次发布数据。

## 发布与质量

| 文件 | 用途 |
|---|---|
| [容量报告](Capacity-Report.json) | `counts` 记录上限与余量，`inventory` 记录各分库，`icon_delivery` 区分可选图片、旧链接、文件体积与缓存地址变化。按实际文件统计，不推算设备占用。 |
| [外链质量](External-Author-Quality-Report.json) | 按地址记录最近检查结果和复核候选。候选不一定在订阅中，当前失效数量应与总订阅取交集。 |
| [高清覆盖](HD-Coverage-Report.json) | 汇总 Emoji 来源、未完成项与旗帜检查。 |
| [Emoji 重试](Emoji-Retry-State.json) | 记录待重试来源和日期，保留冷却安排。 |
| [Apple 去重审计](Apple-PNG-Duplicate-Audit.json) | 记录重复组、额外副本及归类。 |
| [历史专项审计](Project-Side-Optimization-Audit-2026-12-10.json) | 2026-12-10 的验收快照，仅供追溯。 |

## 来源、缓存与登记

| 文件 | 用途 |
|---|---|
| [来源缓存](Source-Cache.json) | 上游来源的缓存，复用前仍需校验。 |
| [App Store 缓存](Apple-App-Store-Cache.json) | 缓存应用查询结果，用于轮询和失败回退。 |
| [App Store 状态](Apple-App-Store-History-State.json) | 维护版本观测、查询进度与重试状态。 |
| [Emoji 来源](Apple-Emoji-Source-Record.json) | 保存表情来源与名称，便于核对映射。 |
| [Google Play 状态](Google-Play-History-State.json) | 记录既有来源、检查与游标。Google 使用登记和历史状态，不另建同名图片缓存。 |
| [Google 候选清单](Google-Play-Discovery-Candidates.json)与[分片目录](Google-Play-Discovery-Candidates/) | 逐片核对数量和 SHA-256。候选未通过审核前不进入订阅。 |

## 保护与兼容

| 文件 | 用途 |
|---|---|
| [删除保护登记](Deleted-Icon-Registry.json) | 仅在用户明确授权后维护，工作流只读，防止误恢复。 |
| [Apple 路径映射](Apple-PNG-Canonical-Map.json) | 记录同一内容的路径归属，防止重复存放和无故换址。 |
| [Icons8 兼容映射](Icons8-Compatibility.json) | 记录旧路径与可选原图的对应关系。只有内容核对通过才可排除重复项。 |

构建基准和历史迁移校验清单只在任务期间传递，不作为长期发布文件。个人图库的来源登记、内部索引和历史账本见[个人图库说明](../Personal-Icon-Libraries/README.md)。
