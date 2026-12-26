---
title: "システム"
description: "『白銀の城』1.0のシステム：7属性の戦闘、ガチャ、探偵パス、装備と触媒、育成、156のチャレンジ、プレゼント。"
appliesTo: "バージョン1.0"
caveat: "ガチャの期間と「探偵パス」の「行動記録」の更新時刻はサーバー時間で、4つのサーバーで異なる。"
lastVerified: 2026-12-15
sources:
  - title: "探偵の戦闘マニュアル その1 (2026-12-11)"
    url: https://silverpalace.elementagames.com/ja-jp/newsDetail?id=221
  - title: "『白銀の城』リリースに関するよくある質問 (2026-12-11)"
    url: https://silverpalace.elementagames.com/ja-jp/newsDetail?id=245
  - title: "期間限定演目「復讐の蟻」開幕 (2026-12-14)"
    url: https://silverpalace.elementagames.com/ja-jp/newsDetail?id=257
  - title: "期間限定モノローグ「彼女の心、炉心」開幕 (2026-12-14)"
    url: https://silverpalace.elementagames.com/ja-jp/newsDetail?id=293
  - title: "「探偵パス」について (2026-12-11)"
    url: https://silverpalace.elementagames.com/ja-jp/newsDetail?id=281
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

| システム | 概要 |
| --- | --- |
| [戦闘](/ja/systems/combat/) | ダメージで敵のブレイク値がたまり、ブレイク状態の敵には致命攻撃ができる |
| [属性](/ja/systems/elements/) | 7つの属性。それぞれに共振効果がある |
| [ガチャ](/ja/systems/banners/) | 演目ではキャラクター、モノローグではモーティヴを獲得できる |
| [探偵パス](/ja/systems/warrant/) | 「行動記録」で行動レベルを上げ、報酬を獲得する |
| [サーバーとアカウント](/ja/systems/accounts/) | 4つのサーバー。同じサーバー内ならプラットフォーム間で進行状況を共有 |
| [動作環境](/ja/systems/requirements/) | PC、iOS、Android、PlayStation 5 |
| [モーティヴ](/ja/systems/motives/) | ★3〜★5のモーティヴ72種。パッシブは5段階[^1] |
| [装備セット](/ja/systems/gear-sets/) | セット効果16種。うち6種は効果の一部に能力値のしきい値がある[^2] |
| [触媒](/ja/systems/catalysts/) | 触媒21種：燃焼6種、電撃5種、重力4種、共通6種[^3] |
| [キャラクター育成](/ja/systems/character-progression/) | キャラクターごとに突破6回、スキルレベル10まで、天賦ノード12個[^4] |
| [育成素材](/ja/systems/upgrade-materials/) | クラス別のスキル・天賦素材27種と、各キャラクターの突破素材[^4] |
| [チャレンジ](/ja/systems/challenges/) | 26グループ156ステージと、各ステージのクライシスレベル・報酬[^5] |
| [敵](/ja/systems/enemies/) | 敵89種の基礎値とレベル別の倍率[^7] |
| [プレゼント](/ja/systems/gifts/) | 絆を深めるプレゼント27種と、それぞれを好むキャラクター[^6] |

[^1]: バージョン1.0.0.25のゲームデータ（Silver Palace Lab リポジトリが公開）: [release-motives.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-motives.json)
[^2]: バージョン1.0.0.25のゲームデータ（Silver Palace Lab リポジトリが公開）: [release-suits.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-suits.json)
[^3]: バージョン1.0.0.25のゲームデータ（Silver Palace Lab リポジトリが公開）: [release-catalysts.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-catalysts.json)
[^4]: バージョン1.0.0.25のゲームデータ（Silver Palace Lab リポジトリが公開）: [release-talents.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-talents.json)
[^5]: バージョン1.0.0.41のゲームクライアントのデータとテキスト（SilverPalaceWiki リポジトリが公開）: [WikiOutput/dungeons_wiki_data.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/dungeons_wiki_data.json)
[^6]: バージョン1.0.0.41のゲームクライアントのデータとテキスト（SilverPalaceWiki リポジトリが公開）: [WikiOutput/characters.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/characters.json)
[^7]: バージョン1.0.0.41のゲームクライアントのデータとテキスト（SilverPalaceWiki リポジトリが公開）: [WikiOutput/enemies.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/enemies.json)
