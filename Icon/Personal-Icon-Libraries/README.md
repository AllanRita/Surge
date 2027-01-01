# 个人图库

[总览](../README.md) · [最新数量与容量](../Workflow-Data/Capacity-Report.json) · [唯一订阅 All.json](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/All.json)

在 Surge 中订阅总图库即可。下表中的分库、索引和登记文件用于维护，不需要单独订阅。所有可选图片都由本仓库托管，手机端的下载和缓存由 Surge 管理。

| 分库 | 收录范围 | 图片链接 |
|---|---|---|
| [Apple 系列](Apple-Series/README.md) | App Store、Emoji、Flags | 版本参数取自最终 PNG 的 SHA-256 |
| [Google 系列](Google-Series/README.md) | Google Play | 版本参数取自最终 PNG 的 SHA-256 |
| [个人补充](Personal-Additions-Icon-Library/README.md) | 手工补充与 Surge 系统图标 | 固定路径，两个图片目录共用一份图库 |

## 如何查找文件

- 在 Apple 或 Google 系列的 `Current-Icon-Libraries/` 查找可选名称和链接，在 `Local-Icon-Assets/` 查找 PNG。源站链接用于更新和追溯。
- `Registration-Index/` 保存抓取输入，`Index-Management/` 汇总当前分库。Apple、Google 分开管理，同一应用在不同平台可以各有一份图片。
- `History-Archive/` 只保存历史记录。每张自有图片对应一条记录，多个来源可以共用一张图片。需要保留的不同版本仍在当前图库可选。
- 个人补充的登记、系统图标和历史记录见[个人补充说明](Personal-Additions-Icon-Library/README.md)。其他作者的图片见[作者图库](../Authors-Icon-Libraries/README.md)。
