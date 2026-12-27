# Following the sources of this site

The pages are written by the pipeline (`pipeline/`) from the official notices (`records/notices.json`), the official site's character text, the game data at a pinned commit (`records/pins.json` `lab`), and the client text and data of the datasets that `sp.csxylic.com` is built from (`mc-ctrl/SilverPalaceWiki`, `WikiOutput/`, at the commit in `records/pins.json` `sp`). `pnpm upstream` compares those sources with what the pages were written from.

```
pnpm upstream            # report. Exit 0: no difference. 1: differences. 2: the check could not be made
pnpm upstream --write    # also record what it saw in upstream/manifest.json
```

It changes no page. `GITHUB_TOKEN`, when set, is sent to the GitHub API for its rate limit.

## What is watched, and where the record is

| Watched | Compared with | Kept in |
| --- | --- | --- |
| The official notice list in English (`/server/index.php/home/news_list?lang=en-us`), every page | The notices `records/notices.json` cites and those seen at the last `--write` | `records/notices.json`, `manifest.json` (`notices.known`) |
| The title and text of every cited notice, in all five languages (`news_detail`) | Their hash at the last `--write` | `manifest.json` (`noticeHash`) |
| The official site's character text (`latest.json`, keys `characters.<n>.*`), in all five languages | Its hash per character at the last `--write` | `manifest.json` (`charHash`) |
| The game data: the newest commit of `AmicBeam/silver_palace_lab` that touches `packages/engine/src/data` (every file there, `release-talents.json` of the progression pages included) | The last commit that touched it at the pin, and the head seen at the last `--write` | `records/pins.json`, `manifest.json` (`dataHead`) |
| The client data and text: the newest commit of `mc-ctrl/SilverPalaceWiki` that touches `WikiOutput` (every file there, the seven that `pipeline/fetch_gametext.py` reads included) | The last commit that touched it at the `sp` pin | `records/pins.json` (`sp`) |

Not watched: the character art on the roles page (a new character also changes the character text), the mainland site `silverpalace.leyuansu.com`, store pages, the `sp.csxylic.com` site itself (its pages are built from the watched datasets) and `silverpalacearchive.com`. A moved `sp` or `lab` pin is the signal to run `python3 -I pipeline/fetch_gametext.py`, `pipeline/build_gametext.py` and `pipeline/build_progression.py`, whose cross-checks against the lab fail on any difference (`pipeline/README.md`).

## The report

One line for each difference, then the notes, then a count. A line reads `kind: id: detail`; the id is a notice id, `<lang>/<notice id>`, `<lang>/<character index>` or a commit. No line names a character or a title.

| Line | Meaning | What to do |
| --- | --- | --- |
| `new banner notice` | A notice whose title names a Limited-Time Repertoire or Monologue | Read it in every language, add it to `records/notices.json` and the banner to `records/banners.json`, run the pipeline |
| `new version notice` | A notice whose title has "version", "update notes" or "patch notes" | Read it. A new version: see "A new version" below |
| `community section may be old` | Comes with a new version notice once `records/community/sources.json` exists | The daily watch looks for guides of the new version (`../COMMUNITY.md`) |
| `new maintenance notice` | A notice with "maintenance" in its title | Read it. A changed date or time the pages give: update the record and run the pipeline |
| `cited notice changed` | A cited notice's title or text changed in one language | Read it against the page; an edited end time or rate goes into `records/banners.json` |
| `new official character` | The official site added a character index in one language | Read the roles page. The character gets a page when the game data has it too (`pipeline/build_records.py`) |
| `official character text changed` | A character's name, epithet, quote or introduction changed | Run `python3 -I pipeline/fetch_official.py --refresh` and the pipeline; the introduction is shown as given |
| `new game data` | The data files changed after the pin | Read the diff of the data path between the two commits; see "Moving the pin" |
| `game text source moved` | `mc-ctrl/SilverPalaceWiki` changed `WikiOutput` after the `sp` pin; the id is its newest commit | Read the diff of `WikiOutput` between the two commits. To take it: set `sp.commit` and `sp.gameVersion` (the commit's `wiki/public/version.json`) in `records/pins.json`, then `python3 -I pipeline/fetch_gametext.py`, `build_gametext.py`, `build_progression.py`, `build_wikidata.py`, `build_pages.py`, `build_items.py`, `build_systems.py`; until then the line stays |
| `game text source not read` | GitHub gave no commit for `WikiOutput` (an error, a rate limit, or no `sp` pin); the other sources were compared | Run again, with `GITHUB_TOKEN` set if the rate limit was hit |
| `note: new notice` | Any other notice: events, guides, statements | Nothing is due. `--write` records it as known |

`check not made` with exit 2 is not a report: fix the cause it names and run again.

A line can wait for a decision: `upstream/held.json` maps its `kind: id` to the reason, the report prints it as `held:` and `--write` leaves it unrecorded. Delete the entry once the decision is made.

## A new version

1. Read the notice in every language (each has its own id; the list is in `cache/news/<lang>/list.json` after `pipeline/fetch_official.py`). Add the version to `records/versions.json` and the notice to `records/notices.json`.
2. Move the pin when the game data has the version (below).
3. Run the pipeline: `python3 -I pipeline/fetch_official.py --refresh`, `build_records.py`, `build_pages.py`, `build_versions.py`. Update the home page in every language where it names a version.
4. `pnpm build`, `node scripts/prose-review.mjs run`, `pnpm verify`, then `pnpm upstream --write`.

## Moving the pin

Set the new commit in `records/pins.json` (`gameVersion` from its `meta.json`), run `python3 -I pipeline/fetch_official.py` and the rest of the pipeline. Read the changed pages' diff before committing: a rarity or element that changed is the game's change. `build_records.py` leaves out an official character that the released roster of the game data lacks, and stops on a released character the official site lacks.

## After updating

`lastVerified` moves only on a page that was read again against its sources. Then `pnpm upstream --write`, and the commit names the lines it answers.
