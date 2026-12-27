---
title: "系统"
description: "《白银之城》1.0 版本的系统：七种属性的战斗、卡池、侦探行令、行装与催化剂、角色养成、156 个历练关卡与礼物。"
appliesTo: "1.0 版本"
caveat: "卡池期间与「侦探行令」行录纪事的更新时间都是服务器时间，四个服务器各不相同。"
lastVerified: 2026-12-15
sources:
  - title: "偵探實戰手冊・一 (2026-12-11)"
    url: https://silverpalace.elementagames.com/zh-tw/newsDetail?id=219
  - title: "《白银之城》公测常见问题 (2026-12-11)"
    url: https://silverpalace.elementagames.com/zh-cn/newsDetail?id=242
  - title: "「蝼蚁的复仇」限时剧目开场 (2026-12-14)"
    url: https://silverpalace.elementagames.com/zh-cn/newsDetail?id=254
  - title: "「她心、炉芯」限时独白开场 (2026-12-14)"
    url: https://silverpalace.elementagames.com/zh-cn/newsDetail?id=290
  - title: "「侦探行令」说明 (2026-12-11)"
    url: https://silverpalace.elementagames.com/zh-cn/newsDetail?id=278
  - title: "AmicBeam/silver_palace_lab：release-motives.json"
    url: https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-motives.json
  - title: "AmicBeam/silver_palace_lab：release-suits.json"
    url: https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-suits.json
  - title: "AmicBeam/silver_palace_lab：release-catalysts.json"
    url: https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-catalysts.json
  - title: "AmicBeam/silver_palace_lab：release-talents.json"
    url: https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-talents.json
  - title: "mc-ctrl/SilverPalaceWiki：WikiOutput/dungeons_wiki_data.json"
    url: https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/dungeons_wiki_data.json
  - title: "mc-ctrl/SilverPalaceWiki：WikiOutput/characters.json"
    url: https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/characters.json
  - title: "mc-ctrl/SilverPalaceWiki：WikiOutput/enemies.json"
    url: https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/enemies.json
---

| 系统 | 简述 |
| --- | --- |
| [战斗](/zh-cn/systems/combat/) | 造成伤害会累积敌人的晕眩值；晕眩状态的敌人可被处决 |
| [属性](/zh-cn/systems/elements/) | 七种属性，各有对应的谐振效应 |
| [卡池](/zh-cn/systems/banners/) | 剧目可获得角色，独白可获得动机 |
| [侦探行令](/zh-cn/systems/warrant/) | 完成行录纪事以提升行录等级，领取奖励 |
| [服务器与账号](/zh-cn/systems/accounts/) | 四个服务器；同一服务器下各平台数据互通 |
| [配置要求](/zh-cn/systems/requirements/) | PC、iOS、Android 与 PlayStation 5 |
| [动机](/zh-cn/systems/motives/) | 72 种动机，三星至五星，被动分五个共感阶段[^1] |
| [套装](/zh-cn/systems/gear-sets/) | 16 种套装效果，其中 6 种有部分效果须某项数值达到门槛[^2] |
| [催化剂](/zh-cn/systems/catalysts/) | 21 种催化剂：燃烧 6 种、电激 5 种、重力 4 种、通用 6 种[^3] |
| [角色养成](/zh-cn/systems/character-progression/) | 每名角色六次突破、技能等级上限 10 与 12 个天赋节点[^4] |
| [养成材料](/zh-cn/systems/upgrade-materials/) | 依身份区分的 27 种技能与天赋材料，以及各角色的突破材料[^4] |
| [历练](/zh-cn/systems/challenges/) | 26 组共 156 个关卡，各关的危情等级与奖励[^5] |
| [敌人](/zh-cn/systems/enemies/) | 89 条敌人基础数值与各等级倍率[^7] |
| [礼物](/zh-cn/systems/gifts/) | 27 种可提升默契的礼物，以及偏好各礼物的角色[^6] |

[^1]: 1.0.0.25 版游戏数据，由 Silver Palace Lab 仓库公开: [release-motives.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-motives.json)
[^2]: 1.0.0.25 版游戏数据，由 Silver Palace Lab 仓库公开: [release-suits.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-suits.json)
[^3]: 1.0.0.25 版游戏数据，由 Silver Palace Lab 仓库公开: [release-catalysts.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-catalysts.json)
[^4]: 1.0.0.25 版游戏数据，由 Silver Palace Lab 仓库公开: [release-talents.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-talents.json)
[^5]: 1.0.0.41 版游戏客户端数据与文字，由 SilverPalaceWiki 仓库公开: [WikiOutput/dungeons_wiki_data.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/dungeons_wiki_data.json)
[^6]: 1.0.0.41 版游戏客户端数据与文字，由 SilverPalaceWiki 仓库公开: [WikiOutput/characters.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/characters.json)
[^7]: 1.0.0.41 版游戏客户端数据与文字，由 SilverPalaceWiki 仓库公开: [WikiOutput/enemies.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/enemies.json)
