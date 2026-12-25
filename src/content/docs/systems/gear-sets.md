---
title: "Gear sets"
description: "The 16 gear set effects of Silver Palace at version 1.0; 6 of them depend partly on a stat threshold."
appliesTo: "Version 1.0"
caveat: "The gear set names and effects are quoted from game client version 1.0.0.41."
lastVerified: 2026-12-25
sources:
  - title: "AmicBeam/silver_palace_lab, release-suits.json"
    url: https://github.com/AmicBeam/silver_palace_lab/blob/c363fb4df588f95ec4259b55fb92a135dc12196b/packages/engine/src/data/release-suits.json
  - title: "mc-ctrl/SilverPalaceWiki, WikiOutput/equipment.json"
    url: https://github.com/mc-ctrl/SilverPalaceWiki/blob/fafb3bf4dd03c0f461b6fcad0e8b2c1c77295f88/WikiOutput/equipment.json
---

| Gear set[^1] | Effect |
| --- | --- |
| 「Queen's Divine Right」 | 「Using a Tactical Assault increases the holder's Skill DMG by 15%. If the holder's CRIT Rate exceeds 50%, their DMG is also increased by 12% for 16s.」[^2] |
| 「To Serve and Protect」 | 「Increases the holder's Resonance CRIT Multiplier by 28.8%. When the holder's Resonance CRIT is 50% or more, they also gain Thunderous Fury, which further increases their Resonance CRIT Multiplier by 28.8%.」[^2] |
| 「Retainer's Code」 | 「Using a Tactical Assault grants Pure Grace to all characters in the team, increasing their Ultimate Charge Efficiency by 10.5% for 50s. If the holder gains a shield while Pure Grace is active, also increases the ATK of all characters in the team by 7% for 50s.」[^2] |
| 「The Pre-Argent Light」 | 「If the holder's Ultimate Charge Efficiency is 125% or more, using a Tactical Assault increases the CRIT DMG of all characters in the team by 20.2% for 50s.」[^2] |
| 「Hippocratic Oath」 | 「Increases the ATK of all characters in the team by 7% for 50s when the holder restores HP. Also increases the Ultimate Charge Efficiency of all characters in the team by 7% for 50s after an Ultimate is unleashed.」[^2] |
| 「Cogs of the City」 | 「Increases the holder's Break Exploit by 220. When the holder's Break Exploit is 500 or more, their Break DMG increases by 8.4%.」[^2] |
| 「Illusion of Life」 | 「Dealing DMG increases the character's Resonance CRIT Multiplier by 13.5% for 16s. Effect stacks up to 3 times.」[^2] |
| 「Elitism」 | 「Grants the holder 1 stack of Lightning whenever they use a Skill. Each stack of Lightning increases the holder's Break DMG by 12% for 20s. Effect stacks up to 2 times.」[^2] |
| 「Centuries of Wisdom」 | 「Grants the holder 1 stack of Precise Planning for 5s when they deal Alba Skill DMG. Additional stacks refresh the duration. Once the holder has 9 stacks of Precise Planning, all existing stacks are expended, increasing their Break DMG by 24% for 20s.」[^2] |
| 「Hey, Jack」 | 「Grants 1 or 3 stacks of All In when hitting the enemy with a Skill or successfully fending off the enemy's red- and yellow-flash attacks respectively. Each stack of All In increases the character's Break DMG by 8% for 5s. Effect stacks up to 3 times.」[^2] |
| 「The Hunter and the Hunted」 | 「Increases the holder's ATK by an additional 12% when their Ultimate Charge Efficiency is 150% or more.」[^2] |
| 「Séance Whispers」 | 「If the holder's Ultimate Charge Efficiency is 125% or more, using a Tactical Assault increases the Resonance CRIT Multiplier of all characters in the team by 20.2% for 50s.」[^2] |
| 「Embers and Flame」 | 「Using an Ultimate increases the holder's CRIT DMG by 48% for 20s.」[^2] |
| 「City Grime Alliance」 | 「Grants 1 Floral Cluster when dealing Glacies DMG, up to 10. All existing Floral Cluster are expended when the holder generates a shield for a character in the team. Every Floral Cluster expended increases the target's ATK by 1% and Ultimate Charge Efficiency by 1.5% for 50s.」[^2] |
| 「Born With a Silver Spoon」 | 「Increases the holder's Ultimate Charge Efficiency by 18%. When the holder unleashes their Ultimate, increases the ATK of all characters in the team by 12% for 50s.」[^2] |
| 「Flora and Fate」 | 「When the holder deals Ignis DMG, increases the ATK of all other characters in the team who share the same Reactor Attribute by 12% for 50s.」[^2] |

## Implement slots

| Slot[^2] | Main stat[^2] |
| --- | --- |
| Head | HP |
| Neck | ATK |
| Secondary Weapon | HP |
| Accessory | DEF |

[^1]: Game data of version 1.0.0.25, as the Silver Palace Lab repository publishes it: [release-suits.json](https://github.com/AmicBeam/silver_palace_lab/blob/c363fb4df588f95ec4259b55fb92a135dc12196b/packages/engine/src/data/release-suits.json)
[^2]: Game client text of version 1.0.0.41, as the SilverPalaceWiki repository publishes it: [WikiOutput/equipment.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/fafb3bf4dd03c0f461b6fcad0e8b2c1c77295f88/WikiOutput/equipment.json)
