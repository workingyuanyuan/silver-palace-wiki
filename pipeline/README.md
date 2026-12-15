# Pipeline

The character and version pages, `src/sidebar.json` and the character art are written from records. Run in this order; each script's docstring says what it reads and writes.

```
python3 -I pipeline/fetch_official.py [--refresh]   # notices, text table, art, pinned game data -> cache/
python3 -I pipeline/build_records.py                # -> records/characters.json
python3 -I pipeline/build_pages.py                  # -> characters/ in every language, public/art/characters/
python3 -I pipeline/build_versions.py               # -> versions/ in every language
python3 -I pipeline/fetch_gametext.py [--refresh]   # sp.csxylic.com and silverpalacearchive.com pages -> cache/gametext/
python3 -I pipeline/build_gametext.py               # -> records/gametext.json (cross-checked against cache/lab/)
python3 -I pipeline/build_pages.py                  # again, once records/gametext.json changed
python3 -I pipeline/build_items.py                  # -> systems/motives, gear-sets, catalysts in every language
python3 -I pipeline/check_prose.py                  # wording kept out of the visible text
```

Game text (`records/gametext.json`, written by `build_gametext.py`, never by hand): for each character the profession, the four skills (普攻, 技能, 绝技, 奇袭技) and 本性 1–6 per form (the Detective's lab ids 1001 and 1002); each Motive's rarity, profession, name, passive name and refinement 1–5 effect; each gear set's and catalyst's name and effect (gear sets with `threshold`, true where the lab gives a stat threshold; catalysts with their element), every text in en, zh-TW, zh-CN, ja and ko, each record with the sp.csxylic.com (and for Motives silverpalacearchive.com) page it was read from. Which language comes from which source: `AGENTS.md`, Decisions, and the script's docstring, which also gives the client's plural template grammar. The script stops, writing nothing, when sp's zh-CN string differs from the lab text of any skill, 本性, gear set or catalyst; it prints, without stopping, a text whose numbers differ from the zh-CN text's (`NUMBERS`), a hand-kept official name or `words` entry (slot labels, 动机, 催化剂, 行装, 启示) in `records/community-names.json` that differs from sp's client string (`NAME`), and a name with no string in a language (`FALLBACK`). `build_pages.py` and `build_items.py` write the text through `build_gametext.py` `inline` and `quoted` (Markdown escapes, line breaks); `scripts/check-gametext.mjs`, run by `scripts/check-dist.mjs`, fails a page whose game text or game-text sources differ from the record.

Hand-kept records: `records/pins.json` (the game data commit), `records/notices.json` (each notice's id per language), `records/banners.json`, `records/versions.json`, `records/terms.json` (element names per language; `catalystElement`, the word for a catalyst whose element is 通用). The home pages are hand-written. `cache/` is not committed.

## Community section

The section 社群攻略 (`/community/`, `../COMMUNITY.md`) is written from `records/community/sources.json` (one record per guide video) and `records/community/claims.json` (one per claim) by `pipeline/build_community.py`, after the pages above:

```
python3 -I pipeline/build_community.py --check <claims.json or folder> [--sources <sources.json>]   # one guide's drafts; writes nothing
python3 -I pipeline/build_community.py      # community/ in every language, src/community-guides.json, the home pages' community row
python3 -I pipeline/check_prose.py
pnpm build && node scripts/prose-review.mjs run && pnpm verify
```

`--check` takes a claims file, or a folder whose JSON files hold `sources` and `claims`; the sources of `records/community/sources.json` count too. It reports every problem at once: kinds and fields, placeholders, languages, tier values against the source's `scale`, subjects, `at` or `reply`, and every sentence resolved in every language, zh-cn included. `--records DIR` builds from `DIR/sources.json` and `DIR/claims.json` instead; `tests/fixtures/community/` is a made-up guide with every kind of claim (its pages are never committed: build again without `--records` to remove them).

Records:

- A source: `id` (`<creator-slug>-<topic>`), `creator`, `platform` (`Bilibili`), `title`, `url` (`https://www.bilibili.com/video/<BV>/`), `published` and `read` (YYYY-MM-DD, UTC+8), `server` (`cn`, `global`, `preview` for the creator preview server 创作者体验服, or `unknown`: a dash on the pages), `version` (`1.0`), `conditions` (the creator's criteria, Simplified as written), `scale` (a tier list's tiers, best first), optional `group` (sources that count as one creator in a comparison) and `note`.
- A claim: `source`, `subject` (a slug of `records/characters.json`, `tier-list` or `beginner`), `kind`, and `at` (second of the video; with `part`, 2 or more, the second within that part of a multi-part video) or `reply` (rpid of the creator's comment). A field a kind does not list fails `--check`. Kinds: `tier` (`value` in the source's scale; optional `cond`, one placeholder such as `{dupe:6}` for a tile that rates the character at that 本性; `group`, the creator's column or row name, Simplified as written; `form`, 雾宁 or 海基, the Detective's form on the tile: a list that rates the two forms apart gets two rows on the tier list), `tip` and `reason` (`text`, `topic`: role, pulls, build, gear, teams, play), `pull` (`text`), `gain` (`item` `{dupe:n}` or `{motive:X}`, `value` the creator's figure as written or a sentence object, optional `cond` and `basis`, what the figure is measured against), `team` (`key`, `label`, `members`: one list per slot, the creator's pick first, optional `note`), `rotation` (optional `team`, a team key of the same source; optional `variant`, such as a cold or hot start; `steps` of `{who, do, note}`, `do` the creator's actions joined by ` > `, from `records/community-names.json` `actions`), `build` (`motive`, `suit`, `catalyst` lists, best first; `revelation`, the 启示 names as shown; `stats` `{main, sub}`; `skills`, `{what, share}` highest priority first, `what` a word of `words` or `actions`; `dupes`, the 本性 levels recommended; optional `note`). Sentences (`text`, `value`, `cond`, `label`, `note`, `basis`, `variant`) are objects with `en`, `zh-tw`, `ja`, `ko`; zh-cn is converted from zh-tw (OpenCC tw2s). A creator's text kept as written (a gain figure, `stats`, a 启示 name) shows in Simplified, and in its s2tw conversion on zh-tw pages.
- Placeholders: `{chr:X}` (release-roster `name`; 雾宁 and 海基 are the Detective's two forms), `{motive:X}`, `{suit:X}`, `{catalyst:X}` (the game data's Simplified names), `{el:X}` (`records/terms.json`), `{dupe:n}` (0 to 6), `{term:X}` (a word of `records/community-names.json` `words`, keyed by the Simplified word: 动机, 启示, 行装, 谐振, 效应伤害, 催化剂, 反应釜, 普攻, 技能, 绝技, 奇袭技, 处决, 蓄力攻击). `--check` notes a zh-tw sentence that writes one of these words outside a placeholder; it does not fail for it, since 技能 in 技能等級 is no Skill.

Names: `records/community-terms.json` holds the game data's Simplified names with their s2tw conversion; `build_community.py` rewrites it from `cache/lab/` whenever the cache holds the data. `records/community-names.json` is hand-kept: the Detective's forms, the official names of Motives that a launch notice gives in each language, the words of tables and rotations, each with its notice (`sp.csxylic.com` where the word is the client's string read there). A Motive, gear set or catalyst is named from `records/gametext.json` in each language first, then from these hand-kept names, then by the Simplified name (s2tw on zh-tw). `pnpm scout` (`pipeline/scout_guides.py`, `records/community/watch.json`, `seen.json`) lists new guides (`../COMMUNITY.md`).
