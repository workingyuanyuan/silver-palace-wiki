# Pipeline

The character and version pages, `src/sidebar.json` and the character art are written from records. Run in this order; each script's docstring says what it reads and writes.

```
python3 -I pipeline/fetch_official.py [--refresh]   # notices, text table, art, pinned game data -> cache/
python3 -I pipeline/build_records.py                # -> records/characters.json
python3 -I pipeline/build_pages.py                  # -> characters/ in every language, public/art/characters/
python3 -I pipeline/build_versions.py               # -> versions/ in every language
python3 -I pipeline/check_prose.py                  # wording kept out of the visible text
```

Hand-kept records: `records/pins.json` (the game data commit), `records/notices.json` (each notice's id per language), `records/banners.json`, `records/versions.json`, `records/terms.json` (element names per language). The home pages are hand-written. `cache/` is not committed.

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
- A claim: `source`, `subject` (a slug of `records/characters.json`, `tier-list` or `beginner`), `kind`, and `at` (second of the video) or `reply` (rpid of the creator's comment). Kinds: `tier` (`value` in the source's scale), `tip` and `reason` (`text`, `topic`: role, pulls, build, gear, teams, play), `pull` (`text`), `gain` (`item` `{dupe:n}` or `{motive:X}`, `value`, optional `cond`), `team` (`key`, `label`, `members`: one list per slot, the creator's pick first, optional `note`), `rotation` (`team`, `steps` of `{who, do, note}`, `do` the creator's actions joined by ` > `, from `records/community-names.json` `actions`), `build` (`motive`, `suit`, `catalyst` lists, best first; `stats` `{main, sub}`; optional `note`). Sentences (`text`, `value`, `cond`, `label`, `note`) are objects with `en`, `zh-tw`, `ja`, `ko`; zh-cn is converted from zh-tw (OpenCC tw2s).
- Placeholders: `{chr:X}` (release-roster `name`; 雾宁 and 海基 are the Detective's two forms), `{motive:X}`, `{suit:X}`, `{catalyst:X}` (the game data's Simplified names), `{el:X}` (`records/terms.json`), `{dupe:n}` (0 to 6).

Names: `records/community-terms.json` holds the game data's Simplified names with their s2tw conversion; `build_community.py` rewrites it from `cache/lab/` whenever the cache holds the data. `records/community-names.json` is hand-kept: the Detective's forms, the official names of Motives that a launch notice gives in each language, the words of tables and rotations, each with its notice. `pnpm scout` (`pipeline/scout_guides.py`, `records/community/watch.json`, `seen.json`) lists new guides (`../COMMUNITY.md`).
