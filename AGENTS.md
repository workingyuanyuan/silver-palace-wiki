# Rules for agents maintaining this site

An unofficial wiki for the game Silver Palace (白銀之城 / 白银之城 / 白銀の城 / 실버 팰리스; by Elementa), at `https://yuanaruru.com/silver-palace-wiki/`. The rules in `../AGENTS.md` apply; this file holds what is specific to this site.

## Decisions

- Languages: English at the root, Traditional Chinese (`/zh-tw/`), Simplified Chinese (`/zh-cn/`), Japanese (`/ja/`) and Korean (`/ko/`) (owner, 2026-12-14). Every language is written from the official edition in that language where one exists, not converted from another (agent); the Simplified Chinese home page cites the Traditional Chinese announcement, which has no Simplified edition. Every page exists in every language.
- Game text is shown as given, never rewritten: a character's quote and introduction as the official site gives them in each language (owner, 2026-12-14). Skill, 本性, gear set and catalyst text and names, and Motive names, come from each language's client edition in the datasets `sp.csxylic.com` is built from (`mc-ctrl/SilverPalaceWiki` `WikiOutput/`, pinned in `records/pins.json` `sp`), zh-cn from the lab's Simplified data; Motive effects come from them as well, zh-cn from the lab, and a 深层动机 (Deep Motive) shows only the refinement levels they give (owner's decision through advisors, 2026-12-25). A client plural template (`1|plural(one=stack,other=stacks)`) shows as the word the game displays. All of it is removed when Elementa or a publisher asks (owner, 2026-12-15).
- A skill, 本性, Motive, gear set or catalyst name with no official string in a language shows the Simplified name, on zh-tw its s2tw conversion, on every page (owner, 2026-12-14 for community guides, 2026-12-15 for fact pages).
- Official art is used whole and credited in `art`, and removed when Elementa asks (owner, 2026-12-14).
- Pages come from records: `pipeline/` writes the character and version pages, `src/sidebar.json` and the art (`pipeline/README.md`). Never edit a generated page by hand.
- The home pages and the Systems pages are hand-written except `motives`, `gear-sets`, `catalysts`, `character-progression` and `upgrade-materials`, which `pipeline/build_items.py` writes from `records/gametext.json`, `records/progression.json` and `records/systems.json`, and `challenges`, `enemies` and `gifts`, which `pipeline/build_systems.py` writes from `records/challenges.json`, `records/enemies.json` and `records/acquaintances.json` (Systems: from the official notices of each language, its slugs kept by hand under `systems` in `src/sidebar.json`; zh-cn from the zh-cn edition where one exists, else from zh-tw by OpenCC with the official Simplified terms) (agent).
- Sections, in the sidebar's and the header's order: Characters (`characters`), Versions (`versions`), Systems (`systems`), Community guides (`community`). A group shows once its index page exists. Systems lists all Motives on one page, a heading each (owner, 2026-12-15), and the gear sets and the catalysts on one page each (agent). The schedules every character shares are on `character-progression`, each material's names and users on `upgrade-materials`; each character page holds its own stats, talents and materials (owner, 2026-12-15).
- From the client data (`mc-ctrl/SilverPalaceWiki` WikiOutput) Systems adds `challenges` (every Challenge stage: Crisis Level, levels and the reward preview's items, not the legacy drop table) and `gifts` (every gift's Trust and preferred characters), each character page its Gifting Guide, `catalysts` the Reactor rules, `gear-sets` the Implement slots and `upgrade-materials` each material's access paths, all as facts in tables; help, tutorial and lore text is not shown, and achievements and Thought Experiment have no page (owner's decision through advisors, 2026-12-25).
- Systems includes `enemies` (owner, 2026-12-26). Show client names, base stats and level multipliers there, and the checked enemy stats for each stage on `challenges` (agent).
- Progression numbers come from those datasets and the lab, each checked against the other where both give it (talent nodes included; owner, 2026-12-15); sp's own derived numbers are left out (agent); the Crisis Level (危情等级) each ascension needs goes on `character-progression`, the datasets' value checked against the lab's `characterBreaks` (owner's decision through advisors, 2026-12-25).
- Primary source: the official notices on `https://silverpalace.elementagames.com/`; a notice has another id in each language (`records/notices.json`). Rarity and element come from the game data in `AmicBeam/silver_palace_lab` at the pinned commit, cited by a footnote on every page that shows them. `SOURCES.md` holds what each source allows and what was taken.
- Banner periods are server time (four servers, each its own); a page gives them as the notice does, with "server time". The launch time keeps the zone of each language's edition: UTC+8 in English and Chinese, JST in Japanese, KST in Korean.
- Look: drawn from the game's 1.0 screens so that a player knows the game at a glance (owner, 2026-12-14): near-black indigo with lavender fog, still stars and glowing spirals in the margins (ink lines on a white-lavender light theme; `scripts/draw-eddies.py` draws them), gold and cream hairlines, h2 medallions drawn as the character screen's round rail buttons with an italic serif Roman numeral, square hairline table panels, header links as slate tabs with a diamond, page notes as a paper document (`src/styles/silver.css`, its head comment); refined from guide-video footage of the launch build (owner, 2026-12-15).
- Community guides (`../COMMUNITY.md`; owner, 2026-12-14): the sources are every 2026-12-12 guide of the launch partner creators and the launch-day guides; pages are the tier list, the beginner page and one page per character with advice beyond a tier, and no teams page (a main damage dealer's teams go on its page, early teams on the beginner page). zh-cn sentences are converted from zh-tw by OpenCC (agent). Commands: `pipeline/README.md`, Community section.
- A character or banner that a notice announces goes on a fact page once it is in the game, not before (owner, 2026-12-14); its notice waits in `upstream/held.json` until then.

## Following the sources

`pnpm upstream`; `upstream/README.md` says what is watched and what to do with each line.

## Commands

```
pnpm build
pnpm verify
pnpm preview
pnpm scout watch
python3 -I pipeline/build_community.py --check <claims.json or folder>
```

`pnpm verify` runs `scripts/check-agents.mjs`, `pipeline/check_prose.py`, the build and `scripts/check-dist.mjs`. After a build, `node scripts/prose-review.mjs run` reads the prose the ledger lacks (`../AGENTS.md`, Acceptance).
