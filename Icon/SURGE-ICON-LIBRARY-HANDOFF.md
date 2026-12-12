# Surge 图标库 — 当前交班（V3.7.0）

仓库 AllanRita/Surge · main。此文档仅记录当前状态和待办。**现行永久规则见 [ICON-LIBRARY-MANAGEMENT-RULES.md](ICON-LIBRARY-MANAGEMENT-RULES.md)**；[README](README.md) 为实际发布统计；[历史交班归档](SURGE-ICON-LIBRARY-HANDOFF-ARCHIVE.md) 仅供追溯，不含可执行现行指令。

## 最新确认结果（2026-12-12）
- #195 / 48933235516：Build、Publish 均成功；原异常阈值、防覆盖、Google 重新登记保护及完整性检查全部恢复且验收通过。已发布 README：All.json 25,392；Apple App Store 1,401、Emoji 3,282、Flags 260、Google 7,609，本地实体与历史 records 各 12,552；可选引用 12,812（260 个 Flags 被 Emoji 共享），未映射记录 0。
- 最新 #196 / 48948430295：Build 成功；Publish 在 Verify build base commit 阶段阻止发布；同期 main 发生独立 Rule/ 提交（比较 2d05899 至 4e4c079 仅 Rule 文件），未覆盖已发布图库。
- #196 纠正：build SHA 通过 job output 传递，Publish checkout 精确构建 SHA，最终比较最新 main 中 Icon/、工作流路径是否变化；仅无关 Rule 变化允许重放发布提交，相关变化仍拒绝。模拟浅克隆和并发测试通过，等待实际运行验收。
- A1：新增全局永久删除 registry 和发布前安全门（可选输出、已知来源映射、所有本地 PNG 内容哈希），Google 候选阻断提前检查。未找到可核验的完整既往明确删除名单，初始 entries 为空，不虚构删除项；保留原有 Google 防重新登记及低清拦截规则。命中有记录的删除内容阻止发布而不自动删除文件。
- A8：现行规则集中、交班精简、旧交班完整单独归档；不得误用历史临时关闭指令。README 链接现行规则和全局保护 registry。
- 本轮仅修改管理文档、安全 registry 和工作流，不变更图标实体、All.json、目录或其他规则集。YAML、bash、Python、删除 registry 模拟测试与独立规则提交/图库提交并发测试通过。
- 待验收：此批次唯一 push 触发工作流，查其编号、Build/Publish 与 Global permanent deletion validation: PASS。运行期间不要编辑 Icon/ 或工作流；结束后核实实际发布数量、历史映射及保护，再更新当前交班。

## 持续维护
- 处理未通过检索验证的 Google 候选及 Emoji 冷却重试；以实际新报告为准，不强制发布，不虚构缺失数量。
- 对照容量预警和图标来源保障，按现行规则继续正常维护；已确认的不同图标版本保存，历史记录只存元数据。
- 每次新聊天先读此文档、现行管理规则、README 及最新 Actions 记录，检查仓库实际状态。历史归档不用于决定现行规则。不得擅自关闭安全或增加订阅链接。

## A2–A7 用户确认 — 2026-12-12
- A2 个人补充全部本地化 + 一对一历史账本（当前登记 1 个 ADN 可信来源）；A3 作者继续外链；A4 Apple/Google 跨平台独立实体保留；A5 所有五个个人本地历史账本 schema-v3，SHA-256、真实首次抓取时间和最后验证时间；无法证实旧日期标记 null，并记录首次登记/证据；A6 70/80/90%分级预警、容量报告与临界自动发现限流；A7 所有新图标最低短边 160px，本地全量校验，外链滚动检测、不擅自删除存量。更高的既定规格不降低。
- 同批代码已通过 YAML/Bash/Python 语法、像素边界和容量阈值测试；#197 修复持续保留，无关 Rule 提交可安全重放发布提交，Icon 或 workflow 输入变化仍强制阻止。实际本地化、五个历史账本、旧图标的尺寸检测与容量报告须下一轮 Build/Publish 验收。
- 此变更先准备于独立分支，等待 #197 完结后比较主分支并合并。任何后续运行中禁止编辑主分支图库/工作流；合并只触发一次工作流。核对最新发布统计，不使用本段旧数值宣称验收。
