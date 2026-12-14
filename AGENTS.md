# Rules for agents maintaining this site

An unofficial wiki for the game Silver Palace (白銀之城 / 白银之城 / 白銀の城 / 실버 팰리스; developer Happy Elements, global service by Elementa), at `https://yuanaruru.com/silver-palace-wiki/`. The rules in `../AGENTS.md` apply; this file holds what is specific to this site.

## Decisions

The build skeleton only, set when it was made (agent, 2026-12-14); the decisions in `../START.md` (Decide per site) that are not below are still open.

- Languages: English at the root, Traditional Chinese (`/zh-tw/`), Simplified Chinese (`/zh-cn/`), Japanese (`/ja/`) and Korean (`/ko/`). Every page exists in every language; `scripts/check-dist.mjs` has no partial languages.
- Sections, in the sidebar's and the header's order: Characters (`characters`), Versions (`versions`), Systems (`systems`), Community guides (`community`). A group shows once its index page exists. The character and version slugs come from `src/sidebar.json`, written by a pipeline still to be built.
- Primary source: the official notices on `https://silverpalace.elementagames.com/`, a Nuxt app whose pages render with JavaScript. A notice's address is `/<lang>/newsDetail?id=<n>` (`/zh-tw/news/<n>` answers 404); its text comes from `/server/index.php/home/news_detail?id=<n>` and the list from `/server/index.php/home/news_list`. `robots.txt` allows every path (read 2026-12-14).
- Skin: a placeholder (`src/styles/silver.css`): the shared Frame block, neutral colours, a plain CSS square before the site name. The look is designed later (`../LOOK.md`).

## Open

- `SOURCES.md`: what each source allows a program to fetch and to reuse, before pages are written from it.
- How pages are produced (hand-written or from records), the questions in `tests/agent-eval/questions.json`, and `pnpm upstream` with `upstream/README.md` (`.github/workflows/upstream.yml` stops with exit 2 until it exists).

## Commands

```
pnpm build
pnpm verify
pnpm preview
```

`pnpm verify` runs `scripts/check-agents.mjs`, `pipeline/check_prose.py`, the build and `scripts/check-dist.mjs`. After a build, `node scripts/prose-review.mjs run` reads the prose the ledger lacks (`../AGENTS.md`, Acceptance).
