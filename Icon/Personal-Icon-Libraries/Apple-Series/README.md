# Apple 系列图库

[个人图库](../README.md) · [最新数量与容量](../../Workflow-Data/Capacity-Report.json) · [唯一订阅 All.json](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/All.json)

[当前图库](Current-Icon-Libraries/)提供可选名称和地址。[本地图片](Local-Icon-Assets/)按实际归属存放。各分库均使用最终 PNG 的 SHA-256 作为链接版本参数，保持已发布地址稳定。

| 分库 | 仓库图片 | 历史记录 |
|---|---|---|
| [App Store](Current-Icon-Libraries/Apple-App-Store-Current-Icon-Library.json) | [应用图标](Local-Icon-Assets/Apple-App-Store-Assets/) | [实体账本](History-Archive/Apple-App-Store-History-Record.json) · [版本明细](History-Archive/Apple-App-Store-Version-History-Record.json) |
| [Emoji](Current-Icon-Libraries/Apple-Emoji-Icon-Library.json) | [表情](Local-Icon-Assets/Apple-Emoji-Assets/) | [表情账本](History-Archive/Apple-Emoji-History-Record.json) |
| [Flags](Current-Icon-Libraries/Apple-Flags-Icon-Library.json) | [旗帜](Local-Icon-Assets/Apple-Flags-Assets/) | [旗帜账本](History-Archive/Apple-Flags-History-Record.json) |

## 统计与维护

- App Store 使用透明圆角。不同地区、活动或历史版本的不同图样仍供选择。相同图片保留来源名称，便于搜索。
- Emoji 来源标注为 240 px，旗帜按 160 px 入库。Emoji 引用的旗帜复用 Flags 的文件和地址。多个国家或地区共用图样时，名称和代码都保留。参见[清晰度报告](../../Workflow-Data/HD-Coverage-Report.json)。
- [登记目录](Registration-Index/)中的 [App Store 登记](Registration-Index/Apple-App-Store-Registration-Index.json)用于更新。[索引目录](Index-Management/)中的[系列索引](Index-Management/Apple-Series-Icon-Library-Index.json)指向 [App Store](Index-Management/Apple-App-Store-Icon-Library-Index.json)、[Emoji](Index-Management/Apple-Emoji-Icon-Library-Index.json) 和 [Flags](Index-Management/Apple-Flags-Icon-Library-Index.json)。
- [历史目录](History-Archive/)仅存元数据。App Store 账本或版本明细达到分片阈值后，原路径提供清单，按清单读取并校验全部分片，不另建订阅。
