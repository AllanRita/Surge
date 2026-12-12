# Surge 图标库 — 当前交班（V3.7.0）

仓库 AllanRita/Surge · main。此文档仅记录当前状态和待办。**现行永久规则见 [ICON-LIBRARY-MANAGEMENT-RULES.md](ICON-LIBRARY-MANAGEMENT-RULES.md)**；[README](README.md) 为实际发布统计；[历史交班归档](SURGE-ICON-LIBRARY-HANDOFF-ARCHIVE.md) 仅供追溯，不含可执行现行指令。

## 最新确认结果（2026-12-12）
- #198 / 48955798581：Build、Publish 均 success；发布提交 1bfd35573bd5922fb76d63ceaf98ddc60256bd75。All.json 25,451；个人补充 1、Apple App Store 1,460、Emoji 3,282、Flags 260、Google 7,609；本地实体和历史记录各 12,612，未映射 0。个人 ADN 已本地化 512×512；五套 schema-v3 历史账本 SHA-256、日期、尺寸验证通过；最低 160px 本地验证、总订阅覆盖、全局永久删除及异常阈值均 PASS。旧外链质量已抽检 60/5,680（59 低于 160 或无效、1 未验证），继续滚动检查，不无授权删除。容量 Apple 登记 2327/3000、Google 历史来源 7679/10000 已进入 70%关注区。
- 双向并发复核：图标工作流固定 Build SHA、仅比较 Icon/ 与自身 workflow；Rule 同步每次推送失败后从最新 main 重建，仅 stage Rule/Upstream，非强制 push。模拟浅克隆/全历史 clone 四场景均通过：Rule 先发布、Icon 先发布、并发改 Icon、并发改图标 workflow；前两者相互保留，后两者拒绝旧数据。#197/#198 实际运行成功，但尚无修复后的真实跨项目同时发布样本；不声称无限重试或所有 GitHub 并发故障均已消除。没有调整 Rule/ 或工作流，仅更新交班记录。
- #197 / 48951799300：Build、Publish 均成功；异常阈值、Google no-restore、全局永久删除、历史一对一与总订阅覆盖日志均 PASS。主分支已发布提交 d73493b5b7c97e2d6b208a3e1b89fcd47051532a，All.json 25,424；App Store 1,433、Emoji 3,282、Flags 260、Google 7,609，实体/历史共 12,584，未映射 0；可选引用 12,844。
- #195 / 48933235516：Build、Publish 均成功；原异常阈值、防覆盖、Google 重新登记保护及完整性检查全部恢复且验收通过。已发布 README：All.json 25,392；Apple App Store 1,401、Emoji 3,282、Flags 260、Google 7,609，本地实体与历史 records 各 12,552；可选引用 12,812（260 个 Flags 被 Emoji 共享），未映射记录 0。
- 最新 #196 / 48948430295：Build 成功；Publish 在 Verify build base commit 阶段阻止发布；同期 main 发生独立 Rule/ 提交（比较 2d05899 至 4e4c079 仅 Rule 文件），未覆盖已发布图库。
- #196 纠正：build SHA 通过 job output 传递，Publish checkout 精确构建 SHA，最终比较最新 main 中 Icon/、工作流路径是否变化；仅无关 Rule 变化允许重放发布提交，相关变化仍拒绝。模拟浅克隆和并发测试通过；#197/#198 正常发布验收成功，真实跨项目同一时间发布样本仍待实际观察。
- A1：新增全局永久删除 registry 和发布前安全门（可选输出、已知来源映射、所有本地 PNG 内容哈希），Google 候选阻断提前检查。未找到可核验的完整既往明确删除名单，初始 entries 为空，不虚构删除项；保留原有 Google 防重新登记及低清拦截规则。命中有记录的删除内容阻止发布而不自动删除文件。
- A8：现行规则集中、交班精简、旧交班完整单独归档；不得误用历史临时关闭指令。README 链接现行规则和全局保护 registry。
- 本轮仅修改管理文档、安全 registry 和工作流，不变更图标实体、All.json、目录或其他规则集。YAML、bash、Python、删除 registry 模拟测试与独立规则提交/图库提交并发测试通过。
- A1/A8 批次 #197 已验收；A2–A7 见下段。

## 持续维护
- 处理未通过检索验证的 Google 候选及 Emoji 冷却重试；以实际新报告为准，不强制发布，不虚构缺失数量。
- 对照容量预警和图标来源保障，按现行规则继续正常维护；已确认的不同图标版本保存，历史记录只存元数据。
- 每次新聊天先读此文档、现行管理规则、README 及最新 Actions 记录，检查仓库实际状态。历史归档不用于决定现行规则。不得擅自关闭安全或增加订阅链接。

## A2–A7 用户确认 — 2026-12-12
- A2 个人补充全部本地化 + 一对一历史账本（当前登记 1 个 ADN 可信来源）；A3 作者继续外链；A4 Apple/Google 跨平台独立实体保留；A5 所有五个个人本地历史账本 schema-v3，SHA-256、真实首次抓取时间和最后验证时间；无法证实旧日期标记 null，并记录首次登记/证据；A6 70/80/90%分级预警、容量报告与临界自动发现限流；A7 所有新图标最低短边 160px，本地全量校验，外链滚动检测、不擅自删除存量。更高的既定规格不降低。
- 同批代码已通过 YAML/Bash/Python 语法、像素边界和容量阈值测试；#197 修复持续保留，无关 Rule 提交可安全重放发布提交，Icon 或 workflow 输入变化仍强制阻止。实际本地化、五个历史账本、本地图标尺寸检测与容量报告已在 #198 验收；远程作者图标质量轮检持续进行。
- #197 已完成，独立分支 fc886319a91b91421713e6940fd5eeeed2bfa81d 经核对无管理/工作流冲突，A2–A7 统一整合到最新 main，保留 #197 全部发布成果。此次提交仅修改工作流、永久规则、交班文档；推送自动触发一次工作流。两阶段成功并验证发布结果，A2–A7 本地化和新账本已验收。运行期间不要编辑主分支图库/工作流。

## Apple App Store 样式统一（2026-12-12，#199 已验收）
- #199 / 48959804601：Build 和 Publish 均 success；发布提交 b0934fb77ef6d3858852b207f9d83802da289b94。All.json 25,461；App Store 1,470 个实体及 1,470 条历史记录（较 #198 增加 10），未映射 0；全部 512×512 PNG，1,470 条均记录转换前后 SHA-256（转换后哈希与账本一致）。4,130 条原始来源观察均为 Apple mzstatic 512×512 图像地址。全库实体/历史各 12,622。
- 构建日志：2,192 个源地址文件（含还原的 canonical aliases）完成转换，最终 1,470 个可选实体圆角与透明度检测 PASS；异常阈值 enforced，永久删除、SHA/尺寸/时间、实体历史一对一、Publish base 检查均通过。其他图库、订阅入口和安全机制保持原规则。
- 官方规格复核：Apple HIG 要求提交未遮罩的方形图层，由系统应用圆角；官方 Icon Composer iPhone/iPad/Mac 设计画布示例为 1024×1024。图库 512×512 CDN 图片是 Surge 使用的已渲染素材，非 App Store 开发者上传资产。现行近似超椭圆透明遮罩不是 Apple 官方精确遮罩，不能声称逐像素相同；仅符合用户要求的 Apple 风格显示。来源：https://developer.apple.com/design/human-interface-guidelines/app-icons/ 与 https://developer.apple.com/documentation/xcode/creating-your-app-icon-using-icon-composer
- 不再重复转换已经合规的图标；新增 App Store 图标采相同样式和入库门禁，其他图库不变。后续正常维护。

## Apple Flags 搜索身份修复与 myTV SUPER 排查（2026-12-12，待验收）
- #199 显示 262 个 Unicode 旗帜序列全覆盖，另 8 个特殊旗帜，270 个来源映射到 260 个物理 PNG；US/UM、FR/CP/MF、NO/BV/SJ、ES/EA、AU/HM、SH/AC/TA、IO/DG 共 7 组同字节共享实体，去重仅显示首个名称导致 US 等搜索失效，并非图片丢失。核验原 US/UM PNG 为 160×160、四角透明。修复全部共享名称，保留 URL、实体和源账本；在 All/Flags/Emoji 及对应内部索引强制审核逻辑来源与名称覆盖。
- myTV SUPER 总订阅共 8 项：iOS 当前及历史 2 项（512×512，实测四角 alpha=0，已圆角），Google Play 2 项（240×240 和 512×512，实测四角 alpha=255，保留官方 Google 原图），第三方 Qure Color/Light/Mini 及 Oasisic 4 项。截图第三张黑底方图可能是旧 iOS 缓存，不能确认设备缓存；仓库实际 iOS 历史 PNG 已圆角。现行 Apple 样式只适用 App Store，不擅自改 Google/作者。此次仅修复旗帜命名和验证。
- 单一工作流提交待验收；安全机制和唯一订阅不变。
