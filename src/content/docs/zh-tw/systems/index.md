---
title: "系統"
description: "《白銀之城》1.0 版本的系統：七種屬性的戰鬥、卡池、偵探行令、行裝與催化劑、角色養成、156 個歷練關卡與禮物。"
appliesTo: "1.0 版本"
caveat: "卡池期間與「偵探行令」行錄紀事的更新時間都是伺服器時間，四個伺服器各不相同。"
lastVerified: 2026-12-15
sources:
  - title: "偵探實戰手冊・一 (2026-12-11)"
    url: https://silverpalace.elementagames.com/zh-tw/newsDetail?id=219
  - title: "《白銀之城》公測常見問題 (2026-12-11)"
    url: https://silverpalace.elementagames.com/zh-tw/newsDetail?id=243
  - title: "「螻蟻的復仇」限時劇目開場 (2026-12-14)"
    url: https://silverpalace.elementagames.com/zh-tw/newsDetail?id=255
  - title: "「她心、爐心」限時獨白開場 (2026-12-14)"
    url: https://silverpalace.elementagames.com/zh-tw/newsDetail?id=291
  - title: "「偵探行令」說明 (2026-12-11)"
    url: https://silverpalace.elementagames.com/zh-tw/newsDetail?id=279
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

| 系統 | 簡述 |
| --- | --- |
| [戰鬥](/zh-tw/systems/combat/) | 造成傷害會累積敵人的暈眩值；暈眩狀態的敵人可被處決 |
| [屬性](/zh-tw/systems/elements/) | 七種屬性，各有對應的諧振效應 |
| [卡池](/zh-tw/systems/banners/) | 劇目可獲得角色，獨白可獲得動機 |
| [偵探行令](/zh-tw/systems/warrant/) | 完成行錄紀事以提升行錄等級，領取獎勵 |
| [伺服器與帳號](/zh-tw/systems/accounts/) | 四個伺服器；同一伺服器內各平台進度互通 |
| [配備需求](/zh-tw/systems/requirements/) | PC、iOS、Android 與 PlayStation 5 |
| [動機](/zh-tw/systems/motives/) | 72 種動機，三星至五星，被動分五個共感階段[^1] |
| [套裝](/zh-tw/systems/gear-sets/) | 16 種套裝效果，其中 6 種有部分效果須某項數值達到門檻[^2] |
| [催化劑](/zh-tw/systems/catalysts/) | 21 種催化劑：燃燒 6 種、電激 5 種、重力 4 種、通用 6 種[^3] |
| [角色養成](/zh-tw/systems/character-progression/) | 每名角色六次突破、技能等級上限 10 與 12 個天賦節點[^4] |
| [養成材料](/zh-tw/systems/upgrade-materials/) | 依身分區分的 27 種技能與天賦材料，以及各角色的突破材料[^4] |
| [歷練](/zh-tw/systems/challenges/) | 26 組共 156 個關卡，各關的危情等級與獎勵[^5] |
| [敵人](/zh-tw/systems/enemies/) | 89 筆敵人基礎數值與各等級倍率[^7] |
| [禮物](/zh-tw/systems/gifts/) | 27 種可提升默契的禮物，以及偏好各禮物的角色[^6] |

[^1]: 1.0.0.25 版遊戲資料，由 Silver Palace Lab 儲存庫公開: [release-motives.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-motives.json)
[^2]: 1.0.0.25 版遊戲資料，由 Silver Palace Lab 儲存庫公開: [release-suits.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-suits.json)
[^3]: 1.0.0.25 版遊戲資料，由 Silver Palace Lab 儲存庫公開: [release-catalysts.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-catalysts.json)
[^4]: 1.0.0.25 版遊戲資料，由 Silver Palace Lab 儲存庫公開: [release-talents.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-talents.json)
[^5]: 1.0.0.41 版遊戲用戶端資料與文字，由 SilverPalaceWiki 儲存庫公開: [WikiOutput/dungeons_wiki_data.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/dungeons_wiki_data.json)
[^6]: 1.0.0.41 版遊戲用戶端資料與文字，由 SilverPalaceWiki 儲存庫公開: [WikiOutput/characters.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/characters.json)
[^7]: 1.0.0.41 版遊戲用戶端資料與文字，由 SilverPalaceWiki 儲存庫公開: [WikiOutput/enemies.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/enemies.json)
