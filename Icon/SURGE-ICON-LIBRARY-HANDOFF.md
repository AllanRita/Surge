# Surge 图标库 — 当前交班（V3.7.0）

仓库 AllanRita/Surge · main。此文档仅记录当前状态和待办。**现行永久规则见 [ICON-LIBRARY-MANAGEMENT-RULES.md](ICON-LIBRARY-MANAGEMENT-RULES.md)**；[README](README.md) 为实际发布统计；[历史交班归档](SURGE-ICON-LIBRARY-HANDOFF-ARCHIVE.md) 仅供追溯，不含可执行现行指令。

## 最新确认结果（2026-12-13）
- #206 / 49050914698：Build、Publish 成功；发布提交 3bbe61960a43d4c1df5543f7f2e56b1a115878fc。七枚地域精确名称 PASS；All.json 25,617，个人补充 8，本地/历史各 12,778，未映射 0。Apple 地区登记 2700/3000 已临界、自动发现暂停；Apple 历史版本 4012/10000，Google 历史 7679/10000。
- 用户批准容量优化：Apple 地区登记上限 6000，Apple 历史版本独立上限 12000；Google 历史仍 10000，总订阅仍 40000，单 JSON 仍 12 MiB。保留 70/80/90% 容量预警及全部安全门；Apple 新发现受登记、历史、订阅剩余 90% 名额三重限流及相关 JSON 临界暂停，已登记图标的维护逻辑不变。修改工作流及总规则，一次提交、一次构建；实际发布与容量报告等待验收。

- #205 / 49043874172：Build、Publish 均 success；发布提交 9b3ea05805228e9510502575cf4df0c6e4a3112d。All.json 25,616，个人补充 8，本地实体和历史各 12,777，可选引用 13,037，未映射 0。
- 用户要求七枚地图按最新策略组名称调整：Asia、West Asia & ME、Oceania、AFRICA、Overseas & Polar Regions；Americas 合并组保留两张独立设计，分别命名 Americas · North America、Americas · Latin America & Caribbean。Europe 仍沿用 Apple Flags。仅调整个人原创区域登记及其发布命名逻辑，同一 URL/PNG/SHA-256 保留，旧名称由历史 source_records 保留。同步新增区域名称发布校验；本次提交触发一次图标工作流，待 Build/Publish 验收；Rule/、唯一订阅及全部安全保护不变。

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

## Apple Flags 搜索身份修复与 myTV SUPER 排查（2026-12-12，#200 已验收）
- #199 显示 262 个 Unicode 旗帜序列全覆盖，另 8 个特殊旗帜，270 个来源映射到 260 个物理 PNG；US/UM、FR/CP/MF、NO/BV/SJ、ES/EA、AU/HM、SH/AC/TA、IO/DG 共 7 组同字节共享实体，去重仅显示首个名称导致 US 等搜索失效，并非图片丢失。核验原 US/UM PNG 为 160×160、四角透明。修复全部共享名称，保留 URL、实体和源账本；在 All/Flags/Emoji 及对应内部索引强制审核逻辑来源与名称覆盖。
- myTV SUPER 总订阅共 8 项：iOS 当前及历史 2 项（512×512，实测四角 alpha=0，已圆角），Google Play 2 项（240×240 和 512×512，实测四角 alpha=255，保留官方 Google 原图），第三方 Qure Color/Light/Mini 及 Oasisic 4 项。截图第三张黑底方图可能是旧 iOS 缓存，不能确认设备缓存；仓库实际 iOS 历史 PNG 已圆角。现行 Apple 样式只适用 App Store，不擅自改 Google/作者。此次仅修复旗帜命名和验证。
- #200 / 48964789183：Build 与 Publish success，发布提交 d94ff77149ce147796a7edee952ee524b83115fc。All.json 25,492；Apple Flags 260 实体/260 历史，270 逻辑来源、7 共享组，全部 7 组中各个代码全名已出现在实际 All.json、Flags 和历史账本；无丢失标准旗帜。App Store 1,501，其他实体不变，实体/历史各 12,653，未映射 0。Flag search identity PASS 270 / 7；异常阈值、永久删除、圆角覆盖及历史一对一检查 PASS。安全机制和唯一订阅不变。

## 旗帜身份去重长期加固（2026-12-12，#201 已验收）
- 用户要求总规则、图标存入、去重、历史、安全及验收规则同步明确实体复用不能丢弃身份。现有 #200 确认修复；本轮另加上一次历史已验收来源对照、所有 260 个（含独立旗帜）名称逐一检查、全部旗帜历史来源到当前实体映射校验。上游漏报不自动恢复，不静默发布。用户确认删除才允许协调更新登记/历史，原永久删除安全门继续强制生效。
- 本批只修改工作流、现行规则和交班文档；不更改原始图片、目录或订阅。#201 / 48968606552：Build 与 Publish success，发布提交 e9e5a15d15d0144307e2de50dbe0e3593b698548；Flags 260 实体/270 逻辑来源，历史、所有名称及映射加固已验收。全库实体与逻辑身份区分的总原则适用所有图库。

## 全 Apple 系列身份保留（2026-12-12，#202 已验收）
- #201 发布后核验：1527 个 Apple App Store 实体，248 个对应多个源名称（221 个至少有一原始名称不在可选显示名）；Emoji 3282 个自有实体，其中 4 个家庭表情实体对应多个源名称且显示名漏别名；Flags 260 实体/270 身份，已修复。全量核查无未映射来源。此次扩展相同的去重身份原则至 App Store 与 Emoji，保持主名称，追加实际缺失源名称；2048 字符组合名上限不改变 240 字符源名限制；同一实体无需新 PNG。总订阅、当前图库、内部索引与源账本逐一校验；当前和历史原始身份均须映射。第三方及 Google 不改名。安全机制继续开启，唯一订阅不变。
- #202 / 48971804441：Build 与 Publish success，发布提交 e71a600daae8ac0696ad53116ce10a790c384ec0278；All.json 25,537，App Store 1,546（250 名称更新），Emoji 3,282（4 更新），Flags 260。Apple 当前/历史来源及搜索名称验证 PASS，实体/历史各 12,698，异常阈值和永久删除 PASS；未实测 Surge 客户端。

## 原创区域策略图标（2026-12-12，#203 已验收后按用户要求撤回）
- 用户截图对应七个策略组：EUROPE、Latin America、North Asia & SEA、ME、AFRICA、OCE & AQ、Overseas Territories。采用原创飘扬旗帜标识 EUR、LATAM、N ASIA/SEA、ME、AFR、OCE/AQ、OVS；512×512 PNG，四角透明，配色区分，不冒充官方国旗。EG 继续使用既有国家旗帜。
- 7 枚通过实际 PNG 解码、透明角、独立 SHA-256 测试；本次提交注册及实体，工作流允许严格限定的仓库内 hash 名原创来源，不下载自身 URL；历史记录首次下载 null / local_original；同期检查所有安全机制。仅个人补充新增，唯一订阅保持不变。
- 图标文件 SHA-256：
  - EUROPE · 欧洲: c1e543cbdd311983ea3f4bea3d67b660c4a8d0eadefc0ed84a5cc9f56f3f7c8e
  - Latin America · LATAM · 拉丁美洲: b45439420229f58efe9e14e580ae91ac4b69883e33dd49a1c973c61d8d58ddea
  - North Asia & SEA · 北亚及东南亚: 6ad0c37de031a104f0dfb450307c52179dc3c313243774682dfbb982b712bca8
  - ME · Middle East · 中东: fdea7b5afd697a7cba6279db2fe07b1a281872dc852a3dfe29817dc9be2edaf5
  - AFRICA · 非洲: 38d08c1800590716d819b15a2b3a3d385a8b9c6c405a4f3605628625ff08a42d
  - OCE & AQ · Oceania & Antarctica · 大洋洲及南极洲: cdca168fd08e2c2fe4676280055754fdfaa4aad0e5d000070837749fd5f11c0d
  - Overseas Territories · OVS · 海外领地: f8fcd5b45a305ba82dad67ee24a88fdcf9ab74e8c6cf284239bd3607d524c7ce

## 区域图标撤回及新版预览（2026-12-12）
- #203 / 48975441603 Build + Publish success，发布提交 0614152341d3a78aa1311be0822594fe6da9fab0；All.json 25,560，个人补充 8，实体/历史 12,721。用户明确撤回上述七枚文字飘扬旗帜，按永久删除规则同批删除其 PNG、登记、总订阅、当前图库、相关历史源记录、映射，登记精确 URL 与 SHA-256；保留 ADN。撤回后 All.json 25,553、个人补充 1、实体/历史 12,714、可选引用 12,974。下一正常工作流复验。
- 新版依用户提供蓝海/浅陆/橙色高亮地球参考制作预览；未经用户明确确认不上传新版，不开始登记或入库。旧图标 SHA 禁止自动恢复，新设计可在批准后以不同哈希独立登记。安全机制及唯一订阅不变。

## 原创八款区域地图旗帜（2026-12-12，用户已确认）
- 用户批准浅蓝统一底色、分区色彩及轻微飘动的八款设计，要求英文名称与 Apple Flags 结构一致；仅存个人补充，明确 Personal 来源，非 Apple 官方。以下为实际登记名及独立 SHA-256：
  - ASIA · East, South & North Asia Flag · North Asia & SEA · HD 512x512 · Personal: 21788c3a7048b6d5418909847374b837e43e20c07532e75601dee0f4a4da157b
  - WEST ASIA · West Asia & Middle East Flag · ME · HD 512x512 · Personal: 79905bb52bf3171b2dbde34d1cef901d832d6e5c41191a185a5fbe286a6a11c0
  - EUROPE · Europe Flag · HD 512x512 · Personal: 8b320f79d9a16553f51dd8af7440766911f9dd441566769d8a44926aed0e4b36
  - OCEANIA · Oceania Flag · HD 512x512 · Personal: 0e47feed90a87cdf10bcf74e8d1254ec4d5c7cbd5b9dc46c07aabc3ccf1076d2
  - NORTH AMERICA · North America Flag · HD 512x512 · Personal: 65b20d6eb55664ec1659f9d01866311d8c14cf32f2499d2e21728856f80481a3
  - LATAM · Latin America & Caribbean Flag · HD 512x512 · Personal: d28c6e38f325cd1f174b7440b37078ccdd1afdf62523eb176c5a2290ba0e8976
  - AFRICA · Africa Flag · HD 512x512 · Personal: e5d2180497a00b1df37c6ec5f6974a231e42601929adb6b0103ee87b31883966
  - OVS · Overseas Territories & Polar Regions Flag · HD 512x512 · Personal: 91bcedb943285d5e90cc560de390e4258ee8307f46288712eeca17a45d208324
- 8 张从已批准预览分离独立 512×512 透明 PNG、四角透明；实际原生旗帜内容短边 281–283px（未放大），解码、尺寸、唯一 SHA 与删除清单检查通过；历史首次抓取 null / local_original，实际登记/验证时间已写入。原七款被拒绝设计的删除记录原样保留。All.json 25,561、个人补充 9、实体/历史各 12,722、可选引用 12,982、未映射 0。大洋洲不高亮南极，南北极单独纳入海外领地图标。订阅、Apple/Google、Rule/ 及安全机制不变。
- 本次为协调数据提交，等待下一正常 Build + Publish 工作流正式验收；不得声称流水线已经通过。

## 极简彩色区域旗帜撤回（2026-12-12）
- 用户明确要求删除上一批八枚浅蓝底分区彩色旗帜，以新深蓝金色地图旗帜参考进行配色和效果优化。仅撤回这八枚旧设计，保留原 7 枚已拒绝图标的永久删除记录，并追加本批精确 URL + SHA-256；同步删除实体、当前图库、登记、映射、总订阅及历史账本。撤回后总订阅 25,553、个人补充 1、物理实体/历史各 12,714、可选引用 12,974。最新工作流 #203 成功，新版本未验收；安全机制、唯一订阅及其他图库保持不变。
- 新版只提供设计预览，等待确认后再上传，不得自动恢复上述七枚及八枚旧版图标。

## 七款原始折叠地图（2026-12-12，用户确认上传）
- 用户提供最终优化图（浅蓝海洋、自然地形、橙色边缘折叠地图），明确授权上传；仅从该原图分离七枚图标，保留原画面，不重绘、不拉伸。欧洲继续用既有 Apple Flags，未新增欧洲图标。英文 Map 命名，个人补充，非 Apple 官方；图示边界和标记为策略组识别用途，不作精确地理边界声明。七枚 512×512 RGBA PNG，原生画面短边 306–315px，透明四角及解码合格，不以放大增加清晰度。SHA-256、登记/验证时间、历史映射同步；15 枚既往删除保护原样保留。
  - ASIA · East, South & North Asia Map · North Asia & SEA · HD 512x512 · Personal: 0d9d8e3124afdbb5c7536bbc651f638ea50f67c32571ac1a7558d1b3d9b136bb
  - WEST ASIA · West Asia & Middle East Map · ME · HD 512x512 · Personal: 1fef8ca625c523b88616f36d93692460e3b5b4fc310d7c95969496ae5e6ead49
  - OCEANIA · Oceania Map · HD 512x512 · Personal: 88254464a7ee51d12e9c570a48d07ffc7041ff3f4355cbd1e868b922d1abfd7a
  - NORTH AMERICA · North America Map · HD 512x512 · Personal: 2b4fa63e243ed723fdfb7b79b753ecc202526f051b9670d6c7628a4e3fef7da4
  - LATAM · Latin America & Caribbean Map · HD 512x512 · Personal: acf48e427e3ee5633930b9607fcab885ef5d9da8d4b4d341b26572cf15dbe20a
  - AFRICA · Africa Map · HD 512x512 · Personal: fa9ea291e919a1c34c212ca3fcfc4a00194e22201ba0e7bfce04e4d355385214
  - OVS · Overseas Territories & Polar Regions Map · HD 512x512 · Personal: 7c879443a4d1428233056068c89b7d31d2152cbaa1c64139e20d49ddebe9cf23
- 协调提交后总订阅 25,560、个人补充 8、实体/历史各 12,721、可选引用 12,981、未映射 0；唯一订阅、其他图库、Rule/、工作流及所有安全机制不变。等待正常 Build + Publish 工作流正式验收；不将静态检查当作工作流已成功。

## 个人补充图库自动触发修复（2026-12-12）
- 最终七款折叠地图上传提交 e9da42245cf5308b1a675ad3bac71503aef8c2e6 未触发工作流，排查确认 BuildIcons.yml 原 push 路径仅自身，定时任务尚未启动。精确增加个人补充登记文件 Personal-Additions-Registration-Index.json 的 push 触发路径；下一次手动新增/删除应与数据统一提交后触发一次。保留 schedule、dispatch、串行、保护和发布逻辑，排除生成产物、Rule/ 和文档，不增加无关任务。此次工作流文件变动触发一轮正式验收，以实际 Actions 记录为准。
