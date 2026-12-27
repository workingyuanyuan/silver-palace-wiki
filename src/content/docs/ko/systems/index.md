---
title: "시스템"
description: "〈실버 팰리스〉 1.0 버전의 시스템: 일곱 속성의 전투, 공연과 독백, 탐정의 지령, 장비와 촉매제, 육성, 챌린지 156개, 선물."
appliesTo: "1.0 버전"
caveat: "공연·독백 기간과 「탐정의 지령」 수행 기록의 초기화 시각은 서버 시간이며, 네 서버마다 다르다."
lastVerified: 2026-12-15
sources:
  - title: "탐정 실전 매뉴얼 1 (2026-12-11)"
    url: https://silverpalace.elementagames.com/ko-kr/newsDetail?id=222
  - title: "<실버 팰리스> 정식 출시 FAQ (2026-12-11)"
    url: https://silverpalace.elementagames.com/ko-kr/newsDetail?id=246
  - title: "「개미의 복수」 기간 한정 공연 오프닝 (2026-12-14)"
    url: https://silverpalace.elementagames.com/ko-kr/newsDetail?id=258
  - title: "「그녀의 마음, 용광로」 기간 한정 독백 오프닝 (2026-12-14)"
    url: https://silverpalace.elementagames.com/ko-kr/newsDetail?id=294
  - title: "「탐정의 지령」 안내 (2026-12-11)"
    url: https://silverpalace.elementagames.com/ko-kr/newsDetail?id=282
  - title: "AmicBeam/silver_palace_lab: release-motives.json"
    url: https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-motives.json
  - title: "AmicBeam/silver_palace_lab: release-suits.json"
    url: https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-suits.json
  - title: "AmicBeam/silver_palace_lab: release-catalysts.json"
    url: https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-catalysts.json
  - title: "AmicBeam/silver_palace_lab: release-talents.json"
    url: https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-talents.json
  - title: "mc-ctrl/SilverPalaceWiki: WikiOutput/dungeons_wiki_data.json"
    url: https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/dungeons_wiki_data.json
  - title: "mc-ctrl/SilverPalaceWiki: WikiOutput/characters.json"
    url: https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/characters.json
  - title: "mc-ctrl/SilverPalaceWiki: WikiOutput/enemies.json"
    url: https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/enemies.json
---

| 시스템 | 요약 |
| --- | --- |
| [전투](/ko/systems/combat/) | 피해를 주면 적의 그로기 게이지가 차고, 그로기 상태의 적은 처형할 수 있다 |
| [속성](/ko/systems/elements/) | 일곱 속성, 속성마다 공명 효과가 있다 |
| [공연과 독백](/ko/systems/banners/) | 공연은 캐릭터를, 독백은 동기를 준다 |
| [탐정의 지령](/ko/systems/warrant/) | 수행 기록으로 수행 레벨을 올려 보상을 받는다 |
| [서버와 계정](/ko/systems/accounts/) | 네 서버. 같은 서버 안에서는 플랫폼 간 진행도 공유 |
| [사양](/ko/systems/requirements/) | PC, iOS, Android, PlayStation 5 |
| [동기](/ko/systems/motives/) | 3성~5성 동기 72종. 패시브는 5단계[^1] |
| [장비 세트](/ko/systems/gear-sets/) | 세트 효과 16종. 그중 6종은 효과 일부에 능력치 기준이 있다[^2] |
| [촉매제](/ko/systems/catalysts/) | 촉매제 21종: 연소 6종, 전격 5종, 중력 4종, 공통 6종[^3] |
| [캐릭터 육성](/ko/systems/character-progression/) | 캐릭터마다 돌파 6회, 스킬 레벨 10까지, 특성 노드 12개[^4] |
| [육성 재료](/ko/systems/upgrade-materials/) | 클래스별 스킬·특성 재료 27종과 캐릭터별 돌파 재료[^4] |
| [챌린지](/ko/systems/challenges/) | 26개 그룹 156개 스테이지와 각 스테이지의 위기 등급·보상[^5] |
| [적](/ko/systems/enemies/) | 적 89종의 기본 능력치와 레벨별 배율[^7] |
| [선물](/ko/systems/gifts/) | 교감도를 올리는 선물 27종과 각 선물을 선호하는 캐릭터[^6] |

[^1]: 1.0.0.25 버전 게임 데이터(Silver Palace Lab 저장소 공개): [release-motives.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-motives.json)
[^2]: 1.0.0.25 버전 게임 데이터(Silver Palace Lab 저장소 공개): [release-suits.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-suits.json)
[^3]: 1.0.0.25 버전 게임 데이터(Silver Palace Lab 저장소 공개): [release-catalysts.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-catalysts.json)
[^4]: 1.0.0.25 버전 게임 데이터(Silver Palace Lab 저장소 공개): [release-talents.json](https://github.com/AmicBeam/silver_palace_lab/blob/a64e64f80d2109766b675eb409372718640b80d8/packages/engine/src/data/release-talents.json)
[^5]: 1.0.0.41 버전 게임 클라이언트 데이터와 텍스트(SilverPalaceWiki 저장소 공개): [WikiOutput/dungeons_wiki_data.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/dungeons_wiki_data.json)
[^6]: 1.0.0.41 버전 게임 클라이언트 데이터와 텍스트(SilverPalaceWiki 저장소 공개): [WikiOutput/characters.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/characters.json)
[^7]: 1.0.0.41 버전 게임 클라이언트 데이터와 텍스트(SilverPalaceWiki 저장소 공개): [WikiOutput/enemies.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/28dd237da42ff14b8b30883fa5a2d789831b3ec8/WikiOutput/enemies.json)
