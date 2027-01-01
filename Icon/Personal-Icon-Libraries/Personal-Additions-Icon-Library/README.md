# 个人补充图库

[个人图库](../README.md) · [最新数量与容量](../../Workflow-Data/Capacity-Report.json) · [唯一订阅 All.json](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/All.json)

[可选图库](Personal-Additions-Icon-Library.json)合并下列两类图片。Surge 系统图标已经计入个人补充总数，统计时只计算一次。

| 类型 | 图片目录 | 登记与映射 |
|---|---|---|
| 手工补充 | [本地 PNG](Local-Icon-Assets/) | [补充登记](Personal-Additions-Registration-Index.json) · [来源映射](Personal-Local-Asset-Record.json) |
| Surge 系统图标 | [系统 PNG](Surge-System-Assets/) | [系统登记](Surge-System-Registration.json) |

## 维护与追溯

- 新的手工补充写入补充登记。工作流校验已登记的仓库原件或获取来源图片，按 PNG 内容的 SHA-256 存放并生成可选图库。系统图标在独立目录维护，沿用固定链接。
- [历史目录](History-Archive/)内的[个人补充账本](History-Archive/Personal-Additions-History-Record.json)记录来源、摘要、尺寸及时间。每张图片只记一条实体记录，不重复保存历史 PNG。
- [旧登记目录](Legacy-Registration-Archive/)保留[拆分前的合并登记](Legacy-Registration-Archive/Legacy-Combined-Custom-Registration-Archive.json)，仅用于追溯，不参与当前构建。
