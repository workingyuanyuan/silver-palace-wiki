# Rules for agents maintaining this site

An unofficial wiki for the game Silver Palace (白銀之城 / 白银之城 / 白銀の城 / 실버 팰리스; by Elementa), at `https://yuanaruru.com/silver-palace-wiki/`. The rules in `../AGENTS.md` apply; this file holds what is specific to this site.

## Decisions

- Languages: English at the root, Traditional Chinese (`/zh-tw/`), Simplified Chinese (`/zh-cn/`), Japanese (`/ja/`) and Korean (`/ko/`) (owner, 2026-12-14). Every language is written from the official edition in that language where one exists, not converted from another (agent); the Simplified Chinese home page cites the Traditional Chinese announcement, which has no Simplified edition. Every page exists in every language.
- Game text (a character's quote and introduction, later skill and item text) is shown as the official site gives it in each language, never rewritten (owner, 2026-12-14).
- Official art is used whole and credited in `art`, and removed when Elementa asks (owner, 2026-12-14).
- Pages come from records: `pipeline/` writes the character and version pages, `src/sidebar.json` and the art (`pipeline/README.md`). Never edit a generated page by hand; the home pages are hand-written.
- Sections, in the sidebar's and the header's order: Characters (`characters`), Versions (`versions`), Systems (`systems`), Community guides (`community`). A group shows once its index page exists.
- Primary source: the official notices on `https://silverpalace.elementagames.com/`; a notice has another id in each language (`records/notices.json`). Rarity and element come from the game data in `AmicBeam/silver_palace_lab` at the pinned commit, cited by a footnote on every page that shows them. `SOURCES.md` holds what each source allows and what was taken.
- Banner periods are server time (four servers, each its own); a page gives them as the notice does, with "server time". The launch time keeps the zone of each language's edition: UTC+8 in English and Chinese, JST in Japanese, KST in Korean.
- Look: drawn from the game's 1.0 screens so that a player knows the game at a glance (owner, 2026-12-14): midnight navy with glowing spirals in the margins (ink lines on the light theme; `scripts/draw-eddies.py` draws them), gold hairlines, h2 medallions with a CSS Roman numeral, tables as panels, page notes as a paper document (`src/styles/silver.css`, its head comment).
- A character or banner that a notice announces goes on a fact page once it is in the game, not before (owner, 2026-12-14); its notice waits in `upstream/held.json` until then.

## Open

- The questions in `tests/agent-eval/questions.json` and the agent test (`../TESTS.md`) before the first publish.

## Following the sources

`pnpm upstream`; `upstream/README.md` says what is watched and what to do with each line.

## Commands

```
pnpm build
pnpm verify
pnpm preview
```

`pnpm verify` runs `scripts/check-agents.mjs`, `pipeline/check_prose.py`, the build and `scripts/check-dist.mjs`. After a build, `node scripts/prose-review.mjs run` reads the prose the ledger lacks (`../AGENTS.md`, Acceptance).
