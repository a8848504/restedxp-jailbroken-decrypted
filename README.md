# RestedXP 无限服升级路线 · 简体中文

面向《魔兽世界》国服无限服。这个社区汉化包收录联盟和部落的 198 篇升级、地下城和职业路线，搭配 RestedXP 自带的新手路线，可一路使用到 60 级。

| 下载 | 适用情况 |
| --- | --- |
| [完整安装包](https://github.com/a8848504/restedxp-jailbroken-decrypted/releases/latest/download/RestedXP-Forever-zhCN-Complete.zip) | 第一次安装。包含 RestedXP 主插件 v4.11.41 和中文路线插件 |
| [只下载路线包](https://github.com/a8848504/restedxp-jailbroken-decrypted/releases/latest/download/RXPDecryptedGuides-zhCN.zip) | 已安装支持无限服的 RestedXP，或使用插件管理器维护主插件 |

## 安装和使用

1. 退出游戏，将下载的 ZIP 解压到 `World of Warcraft/_forever_/Interface/AddOns/`。
2. 确认 `RXPGuides/RXPGuides.toc` 和 `RXPDecryptedGuides/RXPDecryptedGuides.toc` 都位于 `AddOns` 的下一层目录内。
3. 在角色选择界面的「插件」中启用 RestedXP 主插件和「RestedXP 无限服升级路线」。
4. 使用简体中文客户端进入游戏，打开 RestedXP 路线选择器。常规升级选所属阵营的无限服指南。地下城练级、地下城任务和法师 A 怪路线另列。游戏会按阵营、职业和等级筛选章节。

使用路线包更新时，只需替换 `RXPDecryptedGuides` 文件夹。主插件和路线包独立更新。

## 汉化范围和用词

任务名按任务 ID 对应简体中文数据。NPC、物品、技能和地点对照无限服客户端数据、QuestieDB 的 Forever 简体中文表，以及 WoWeuCN 的无限服补充词条。例如，任务 96392 显示为「法森的守望」，指引中的 NPC 显示为「大地先知法森」。路线正文按实际操作区分怪物「刷新」、角色「复活」、猎人「驯服」和副本内「退队传送」等场景。[客户端数据](https://github.com/salty-max/wow-data) · [QuestieDB](https://github.com/Questie/QuestieDB/tree/e1850586952b2968cfe17bc2382eb7ece3cdb5af/l10n/Forever) · [WoWeuCN Plus](https://www.curseforge.com/wow/addons/woweucn-plus/files/9870470)

本版对应上游 2026 年 11 月 12 日的第 24 版路线快照，国服接口版本为 16001。简体中文客户端加载中文路线，其余客户端沿用上游英文路线。汉化版还校正了湿地法师路线通往暮色森林下篇、部落尘泥沼泽通往剃刀高地的两个下一章目标。

## 验证

可使用 Python 3 和 Lua 5.1，在仓库根目录运行以下离线检查。

```sh
python3 tests/verify.py "/path/to/Interface/AddOns/RXPGuides" lua5.1
```

检查逐行对照两套路线的坐标、任务参数、职业条件、物品和技能图标，再用 RestedXP 自带的 GuideLoader 注册各语言路线。另行核对主插件新手路线接入本包的章节。实际游戏中的导航、任务触发和完成判定仍需进游戏验证。

## 来源

中文路线基于 ah682 发布的社区路线快照。路线内容归原作者，RestedXP 主插件和图标归 RestedXP。完整包保留主插件及第三方库的许可文件。[上游仓库](https://github.com/ah682/restedxp-jailbroken-decrypted) · [上游安装说明](README.upstream.md) · [RestedXP 主插件 v4.11.41](https://github.com/RestedXP/RXPGuides/releases/tag/v4.11.41) · [署名与许可说明](NOTICE.md)
