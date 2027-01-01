---
title: "Enemies"
description: "In Silver Palace, 89 enemy templates share one set of HP, ATK and DEF multipliers for levels 1–120."
appliesTo: "Version 1.0.0.41"
caveat: "A dash marks missing data. Base stats precede level scaling. Even at level 1, DEF is 1.05 times its base value."
lastVerified: 2026-12-26
sources:
  - title: "mc-ctrl/SilverPalaceWiki, WikiOutput/enemies.json"
    url: https://github.com/mc-ctrl/SilverPalaceWiki/blob/0543246dee58dde295001a52dd0a01d6cee8a95a/WikiOutput/enemies.json
  - title: "mc-ctrl/SilverPalaceWiki, WikiOutput/dungeons_wiki_data.json"
    url: https://github.com/mc-ctrl/SilverPalaceWiki/blob/0543246dee58dde295001a52dd0a01d6cee8a95a/WikiOutput/dungeons_wiki_data.json
---

## Base stats

Multiply each base stat by its level multiplier. In [Challenges](/systems/challenges/), apply the stage multiplier before dropping the fractional part.[^1][^2]

| Enemies[^1] | ID | HP | ATK | DEF |
| --- | --- | --- | --- | --- |
| Werewolf | 1 | — | — | — |
| Gang Muscle | 4 | 279 | 33 | 200 |
| "Cinderella" | 9001 | 2,400 | 25 | 200 |
| "Cinderella" | 9002 | 2,400 | 25 | 200 |
| "Cinderella" | 9003 | 2,400 | 25 | 200 |
| "Cinderella" | 9004 | 2,400 | 25 | 200 |
| "Cinderella" | 9005 | 2,400 | 25 | 200 |
| Gang Muscle | 30001 | 279 | 33 | 200 |
| Gang Muscle | 30002 | — | — | — |
| Gang Enforcer | 30003 | 465 | 33 | 200 |
| Gang Hound | 30004 | — | — | — |
| Savage Enforcer | 30010 | 931 | 26 | 200 |
| Highway Raider "Avius" | 30020 | 1,862 | 27 | 200 |
| Security Personnel | 31001 | 279 | 33 | 200 |
| Security Personnel | 31002 | 279 | 33 | 200 |
| Security Personnel | 31003 | 279 | 33 | 200 |
| Security Personnel | 31004 | 279 | 33 | 200 |
| Security Captain | 31005 | 465 | 33 | 200 |
| Security Elite "Scorpion Tail" | 31006 | 931 | 26 | 200 |
| Security Personnel | 31007 | 279 | 33 | 200 |
| Security Captain | 31008 | 465 | 33 | 200 |
| Security Personnel | 31009 | 279 | 33 | 200 |
| Factory Castigator "Jaws" | 31010 | 931 | 26 | 200 |
| Street Punkster | 32001 | 279 | 33 | 200 |
| Street Punkster | 32002 | 279 | 33 | 200 |
| Punk Boss | 32003 | 465 | 33 | 200 |
| Street Ace | 32004 | 931 | 26 | 200 |
| Soulless Lord | 33001 | — | — | — |
| Surveillance Unit "Spider Eye" | 33002 | 70 | 16 | 200 |
| Security Hatch | 33003 | 93 | 16 | 200 |
| Goods Guardian "Clam-Class" | 33004 | 931 | 26 | 200 |
| Garrison Knight: Female | 34001 | 931 | 26 | 200 |
| Squire | 34002 | 465 | 33 | 200 |
| Squire | 34003 | 465 | 33 | 200 |
| Garrison Knight | 34004 | — | — | — |
| Butler: Numberless | 35001 | 465 | 33 | 200 |
| Defence Expert | 35002 | 698 | 26 | 65 |
| Arms Specialist | 35003 | 698 | 26 | 200 |
| Arms Specialist | 35004 | 698 | 26 | 200 |
| Defence Expert | 35005 | 698 | 26 | 65 |
| Defence Expert | 35006 | 698 | 26 | 65 |
| Cleaning Maid | 35007 | 279 | 33 | 200 |
| Werewolf | 36001 | 931 | 26 | 200 |
| Werewolf | 36002 | 960 | 26 | 200 |
| Werewolf | 36003 | 465 | 26 | 200 |
| Werewolf | 36004 | 931 | 26 | 200 |
| Theriomania Afflicted: Female | 36005 | — | — | — |
| Theriomania Afflicted: Male | 36006 | — | — | — |
| Theriomania Afflicted: Female | 36007 | 279 | 33 | 200 |
| Theriomania Afflicted: Male | 36008 | 279 | 33 | 200 |
| Harpy | 37001 | 931 | 26 | 200 |
| Armed Officer | 38001 | 698 | 26 | 200 |
| Armed Officer | 38002 | 698 | 26 | 200 |
| Foreign Thief | 39001 | — | — | — |
| Secret Society Steward | 41010 | 931 | 26 | 200 |
| Waxghoul | 42001 | 279 | 33 | 200 |
| Waxghoul | 42002 | 465 | 26 | 200 |
| Waxdrip | 42010 | 279 | 33 | 200 |
| Waxbound: Male | 42011 | 279 | 33 | 200 |
| Waxbound: Female | 42012 | 279 | 33 | 200 |
| Waxghoul | 42999 | — | — | — |
| Silverium Spillage: Fulmen | 43001 | 93 | 16 | 200 |
| Silverium Spillage: Ignis | 43002 | 93 | 16 | 200 |
| Silverium Spillage: Glacies | 43003 | 93 | 16 | 200 |
| Silverium Spillage: Alba | 43004 | 93 | 16 | 200 |
| Silverium Spillage: Radiatio | 43005 | 93 | 16 | 200 |
| Silverium Spillage: Gravitas | 43006 | 93 | 16 | 200 |
| Silverium Spillage: Ferrugo | 43007 | 93 | 16 | 200 |
| Vita et Mors | 70101 | 2,400 | 25 | 200 |
| Rex \| Superintendent | 71001 | 1,862 | 28 | 200 |
| Security Captain "Redback Spider" | 72001 | 1,862 | 27 | 200 |
| "Lead" & "Chief" | 72002 | 1,397 | 28 | 200 |
| "Lead" & "Chief" | 72003 | 1,397 | 28 | 200 |
| "Lead" & "Chief" | 72004 | 1,397 | 28 | 200 |
| "Lead" & "Chief" | 72005 | 1,397 | 28 | 200 |
| Academic Rebels "The Unruly Trio" | 73001 | 1,241 | 28 | 200 |
| Academic Rebels "The Unruly Trio" | 73002 | 1,241 | 28 | 200 |
| Academic Rebels "The Unruly Trio" | 73003 | 1,241 | 28 | 200 |
| Small Vault "Heavy-Clam Class" | 74001 | 1,862 | 27 | 200 |
| The Devourer "Glutton" | 75001 | 1,862 | 27 | 200 |
| Soulless Lord | 76001 | 1,862 | 28 | 200 |
| Soulless Lord | 76002 | 1,862 | 28 | 200 |
| Medallion Knight | 77001 | 1,862 | 24 | 200 |
| Street Tyrant "Quarterback" | 78001 | 1,862 | 27 | 200 |
| Longblade Specialist | 78002 | 1,862 | 27 | 200 |
| Banshee "Bloodweeper Vulture" | 79001 | 1,862 | 27 | 200 |
| Foreign Felon "Tailbreak" | 80101 | 2,421 | 27 | 200 |
| Arms Smuggler "Copper Finger" | 80201 | 1,862 | 27 | 200 |
| Statue of the Nameless Saint | 81001 | — | — | — |
| Statue of the Nameless Saint | 81002 | — | — | — |
| The Soulless | 83001 | — | — | — |
| The Soulless | 83002 | — | — | — |
| Paraffin | 83003 | 1,862 | 28 | 200 |
| "Cinderella" | 900101 | 2,400 | 25 | 200 |
| "Cinderella" | 900201 | 2,400 | 25 | 200 |
| "Cinderella" | 900301 | 2,400 | 25 | 200 |
| "Cinderella" | 900401 | 2,400 | 25 | 200 |
| Gang Muscle | 3000101 | 279 | 33 | 200 |
| Gang Muscle | 3000999 | 279 | 33 | 200 |
| Punk Boss | 3200301 | 465 | 33 | 200 |
| Street Ace | 32004999 | 931 | 26 | 200 |
| Arms Specialist | 35004015 | 698 | 26 | 200 |

## Level multipliers

| Level[^1] | HP | ATK | DEF |
| --- | --- | --- | --- |
| 1 | ×1.0000 | ×1.0000 | ×1.0500 |
| 2 | ×1.0681 | ×1.0642 | ×1.1000 |
| 3 | ×1.1416 | ×1.1325 | ×1.1500 |
| 4 | ×1.2209 | ×1.2053 | ×1.2000 |
| 5 | ×1.3063 | ×1.2828 | ×1.2500 |
| 6 | ×1.3985 | ×1.3652 | ×1.3000 |
| 7 | ×1.4980 | ×1.4527 | ×1.3500 |
| 8 | ×1.6052 | ×1.5456 | ×1.4000 |
| 9 | ×1.7207 | ×1.6441 | ×1.4500 |
| 10 | ×1.8453 | ×1.7486 | ×1.5000 |
| 11 | ×1.9795 | ×1.8591 | ×1.5500 |
| 12 | ×2.1241 | ×1.9760 | ×1.6000 |
| 13 | ×2.2799 | ×2.0996 | ×1.6500 |
| 14 | ×2.4476 | ×2.2301 | ×1.7000 |
| 15 | ×2.6281 | ×2.3677 | ×1.7500 |
| 16 | ×2.8224 | ×2.5126 | ×1.8000 |
| 17 | ×3.0314 | ×2.6652 | ×1.8500 |
| 18 | ×3.2562 | ×2.8255 | ×1.9000 |
| 19 | ×3.4978 | ×2.9939 | ×1.9500 |
| 20 | ×3.7575 | ×3.1706 | ×2.0000 |
| 21 | ×4.0364 | ×3.3556 | ×2.0500 |
| 22 | ×4.3359 | ×3.5493 | ×2.1000 |
| 23 | ×4.6572 | ×3.7516 | ×2.1500 |
| 24 | ×5.0019 | ×3.9629 | ×2.2000 |
| 25 | ×5.3714 | ×4.1832 | ×2.2500 |
| 26 | ×5.7674 | ×4.4126 | ×2.3000 |
| 27 | ×6.1914 | ×4.6511 | ×2.3500 |
| 28 | ×6.6452 | ×4.8988 | ×2.4000 |
| 29 | ×7.1306 | ×5.1558 | ×2.4500 |
| 30 | ×7.6495 | ×5.4219 | ×2.5000 |
| 31 | ×8.2038 | ×5.6972 | ×2.5500 |
| 32 | ×8.7956 | ×5.9816 | ×2.6000 |
| 33 | ×9.4269 | ×6.2750 | ×2.6500 |
| 34 | ×10.1000 | ×6.5772 | ×2.7000 |
| 35 | ×10.8170 | ×6.8881 | ×2.7500 |
| 36 | ×11.5803 | ×7.2076 | ×2.8000 |
| 37 | ×12.3922 | ×7.5352 | ×2.8500 |
| 38 | ×13.2552 | ×7.8709 | ×2.9000 |
| 39 | ×14.1717 | ×8.2143 | ×2.9500 |
| 40 | ×15.1442 | ×8.5651 | ×3.0000 |
| 41 | ×16.1754 | ×8.9229 | ×3.0500 |
| 42 | ×17.2678 | ×9.2874 | ×3.1000 |
| 43 | ×18.4240 | ×9.6582 | ×3.1500 |
| 44 | ×19.6467 | ×10.0348 | ×3.2000 |
| 45 | ×20.9385 | ×10.4169 | ×3.2500 |
| 46 | ×22.3021 | ×10.8039 | ×3.3000 |
| 47 | ×23.7401 | ×11.1954 | ×3.3500 |
| 48 | ×25.2552 | ×11.5910 | ×3.4000 |
| 49 | ×26.8499 | ×11.9901 | ×3.4500 |
| 50 | ×28.5267 | ×12.3922 | ×3.5000 |
| 51 | ×30.2882 | ×12.7969 | ×3.5500 |
| 52 | ×32.1368 | ×13.2037 | ×3.6000 |
| 53 | ×34.0747 | ×13.6121 | ×3.6500 |
| 54 | ×36.1043 | ×14.0217 | ×3.7000 |
| 55 | ×38.2275 | ×14.4319 | ×3.7500 |
| 56 | ×40.4465 | ×14.8424 | ×3.8000 |
| 57 | ×42.7630 | ×15.2528 | ×3.8500 |
| 58 | ×45.1787 | ×15.6627 | ×3.9000 |
| 59 | ×47.6951 | ×16.0717 | ×3.9500 |
| 60 | ×50.3135 | ×16.4796 | ×4.0000 |
| 61 | ×53.0352 | ×16.8861 | ×4.0500 |
| 62 | ×55.8609 | ×17.2909 | ×4.1000 |
| 63 | ×58.7914 | ×17.6939 | ×4.1500 |
| 64 | ×61.8272 | ×18.0950 | ×4.2000 |
| 65 | ×64.9684 | ×18.4941 | ×4.2500 |
| 66 | ×68.2150 | ×18.8912 | ×4.3000 |
| 67 | ×71.5668 | ×19.2863 | ×4.3500 |
| 68 | ×75.0230 | ×19.6796 | ×4.4000 |
| 69 | ×78.5829 | ×20.0711 | ×4.4500 |
| 70 | ×82.2454 | ×20.4613 | ×4.5000 |
| 71 | ×86.0089 | ×20.8502 | ×4.5500 |
| 72 | ×89.8719 | ×21.2384 | ×4.6000 |
| 73 | ×93.8323 | ×21.6263 | ×4.6500 |
| 74 | ×97.8878 | ×22.0145 | ×4.7000 |
| 75 | ×102.0359 | ×22.4035 | ×4.7500 |
| 76 | ×106.2739 | ×22.7940 | ×4.8000 |
| 77 | ×110.5985 | ×23.1869 | ×4.8500 |
| 78 | ×115.0066 | ×23.5829 | ×4.9000 |
| 79 | ×119.4945 | ×23.9831 | ×4.9500 |
| 80 | ×124.0584 | ×24.3886 | ×5.0000 |
| 81 | ×128.7454 | ×24.8005 | ×5.0500 |
| 82 | ×133.6094 | ×25.2193 | ×5.1000 |
| 83 | ×138.6573 | ×25.6452 | ×5.1500 |
| 84 | ×143.8958 | ×26.0783 | ×5.2000 |
| 85 | ×149.3323 | ×26.5187 | ×5.2500 |
| 86 | ×154.9742 | ×26.9666 | ×5.3000 |
| 87 | ×160.8292 | ×27.4220 | ×5.3500 |
| 88 | ×166.9054 | ×27.8851 | ×5.4000 |
| 89 | ×173.2112 | ×28.3561 | ×5.4500 |
| 90 | ×179.7552 | ×28.8349 | ×5.5000 |
| 91 | ×186.5464 | ×29.3219 | ×5.5500 |
| 92 | ×193.5942 | ×29.8171 | ×5.6000 |
| 93 | ×200.9083 | ×30.3207 | ×5.6500 |
| 94 | ×208.4988 | ×30.8327 | ×5.7000 |
| 95 | ×216.3760 | ×31.3534 | ×5.7500 |
| 96 | ×224.5508 | ×31.8829 | ×5.8000 |
| 97 | ×233.0344 | ×32.4214 | ×5.8500 |
| 98 | ×241.8386 | ×32.9689 | ×5.9000 |
| 99 | ×250.9754 | ×33.5257 | ×5.9500 |
| 100 | ×260.4574 | ×34.0919 | ×6.0000 |
| 101 | ×270.2976 | ×34.6677 | ×6.0500 |
| 102 | ×280.5096 | ×35.2531 | ×6.1000 |
| 103 | ×291.1074 | ×35.8485 | ×6.1500 |
| 104 | ×302.1056 | ×36.4539 | ×6.2000 |
| 105 | ×313.5193 | ×37.0696 | ×6.2500 |
| 106 | ×325.3642 | ×37.6956 | ×6.3000 |
| 107 | ×337.6567 | ×38.3322 | ×6.3500 |
| 108 | ×350.4135 | ×38.9796 | ×6.4000 |
| 109 | ×363.6523 | ×39.6379 | ×6.4500 |
| 110 | ×377.3913 | ×40.3073 | ×6.5000 |
| 111 | ×391.6494 | ×40.9880 | ×6.5500 |
| 112 | ×406.4461 | ×41.6802 | ×6.6000 |
| 113 | ×421.8018 | ×42.3841 | ×6.6500 |
| 114 | ×437.7378 | ×43.0999 | ×6.7000 |
| 115 | ×454.2757 | ×43.8278 | ×6.7500 |
| 116 | ×471.4385 | ×44.5680 | ×6.8000 |
| 117 | ×489.2497 | ×45.3207 | ×6.8500 |
| 118 | ×507.7338 | ×46.0861 | ×6.9000 |
| 119 | ×526.9163 | ×46.8644 | ×6.9500 |
| 120 | ×546.8235 | ×47.6558 | ×7.0000 |

[^1]: Game client data and text of version 1.0.0.41, as the SilverPalaceWiki repository publishes it: [WikiOutput/enemies.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/0543246dee58dde295001a52dd0a01d6cee8a95a/WikiOutput/enemies.json)
[^2]: Game client data and text of version 1.0.0.41, as the SilverPalaceWiki repository publishes it: [WikiOutput/dungeons_wiki_data.json](https://github.com/mc-ctrl/SilverPalaceWiki/blob/0543246dee58dde295001a52dd0a01d6cee8a95a/WikiOutput/dungeons_wiki_data.json)
