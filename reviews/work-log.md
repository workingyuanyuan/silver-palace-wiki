# Work log

Who wrote and checked what. Newest first.

## 2027-01-02: lab pin moved (b37a901129); SilverPalaceWiki 1.0.0.46 still held

- `pnpm upstream` reported new game data (b37a901129, pinned 456865ef6a) and the game text source moved (3bc45c0692, pinned 0543246dee). An unattended run (Claude Opus 5.6) did the work.
- Lab: the eight pinned files are byte-equal. Only `enemies.json`, the calculator's own targets, changed: seven targets' `stunDurationSec` is now 16 (was 5) and their `weakDurationSec` (11) is gone. The pipeline does not read it, and no Systems page gives a Stun duration. Its `meta.json` still says 1.0.0.25.
- SilverPalaceWiki: between 69d1ea4c7a, compared on 2027-01-01, and 3bc45c0692 the seven files and `version.json` (1.0.0.46) are byte-equal; in `WikiOutput` only `combat/manifest.json` and `combat/enemies/custom_dummy.json` changed, which are not read. What 1.0.0.46 would change on the pages is in the entry below. Still held, under the new id, for the same reason; the entry of 69d1ea4c7a, no longer reported, is removed.
- The pipeline, rerun from an empty cache with its cross-checks, changed only the lab commit in records and source links; the Systems index and elements pages got the same link change by script. A script compared every changed file under `src/` and `records/` with its old text after swapping the commits: 144 files, 534 lines, no other change. `lastVerified` stays.
- The prose reader had 0 units to read. `pnpm verify` passes.

## 2027-01-01: lab pin moved (456865ef6a); SilverPalaceWiki 1.0.0.46 held

- `pnpm upstream` reported notice 448, new game data (456865ef6a, pinned c70734c3d8) and the game text source moved (69d1ea4c7a, pinned 0543246dee). An unattended run (Claude Opus 5.6) did the work. Notice 448 is the 12-31 list of known issues of version 1.0, not a new version; no page gives a list of issues. The 12-31 fix notice (388 in English, an edited notice that `pnpm upstream` does not report) was read too; its fix 20 (attacks extend the Stun of a Stunned enemy) agrees with the combat page.
- Lab: six of the eight pinned files are byte-equal. `release-roster.json` (Red Rose's 本性 5, `combatAffixes`) and `release-talents.json` (`skillReactorAffixes`) differ only in fields of the calculator that the pipeline does not read. Its `meta.json` still says 1.0.0.25.
- SilverPalaceWiki 1.0.0.46, compared and run through the pipeline as a trial, then put back. The pages would change in: the text of four catalysts in en, zh-tw, ja and ko (Titanite, Refined Tourmaline, Galmei and Fluorescent Uranium name the partner catalyst, as the zh-CN text of 1.0.0.41 already did, where they named its buff); one enemy's Japanese name (41010, 秘密結社の管理人 to 秘密結社の幹部). The slot label 普攻 becomes 基本攻撃 in ja and 기본 공격 in ko, which `records/community-names.json` has as 通常攻撃 and 일반적인 공격. The cross-checks passed. Held in `upstream/held.json`, since the scripts write 1.0.0.41 as fixed text in the caveats.
- The pipeline rerun changed only the lab commit in records and source links; the Systems index and elements pages got the same link change by script. A script compared every changed file under `src/` and `records/` with its old text after swapping the commits: no other change. `lastVerified` stays.
- The prose reader had 0 units to read. `pnpm verify` passes.

## 2026-12-31: both data pins moved (lab c70734c3d8, SilverPalaceWiki 0543246dee)

- `pnpm upstream` reported new game data (c70734c3d8, pinned e5204866a9) and the game text source moved (0543246dee, pinned 441e5d432e). An unattended run (Claude Opus 5.6) compared every pinned file of both repositories. Lab: seven of the eight files are byte-equal; `release-roster.json` differs in one value, the calculator's stack cap of Gucia's 本性 2 team buff (`combatAffixes`, 3 to 1), which the pipeline does not read and no page states; the game text beside it is unchanged. Its `enemies.json`, the calculator's own targets, is not read either. SilverPalaceWiki: the seven files and `version.json` are byte-equal; `WikiOutput/combat/` is a new folder, not read. The game versions stay 1.0.0.25 and 1.0.0.41.
- The whole pipeline, rerun from an empty cache with its cross-checks, changed only the commit in records and source links; the Systems index and elements pages got the same link change by script. A script compared every changed file under `src/` and `records/` with its old text after swapping the two commits: 163 files, 1,346 lines, no other change. `lastVerified` stays.
- The prose reader had 0 units to read. `pnpm verify` passes.

## 2026-12-30: Bilibili guides on the Detective, Cinderella, Susan and Alf

- 128 candidates. Taken: BV18c1fz2EHv (长风ei, the Detective's 26-second loop), BV1MUUVzZEcX (银城攻略事务所, Cinderella), BV1Z7SwzGEDf (漫语-倾心, Susan) and BV1QB1fznEen (QuichilOvO, Alf); 49 claims in five languages. 4 declined from the title and listing alone (`records/community/seen.json`); 120 left unrecorded for a later run. New creator in `watch.json`: QuichilOvO.
- Claude Opus 5.6 wrote the claims from captions, sampled frames, the charts, the pinned comments and the creators' replies. The captions of BV1Z7SwzGEDf were unreadable to OCR, so its text comes from Bilibili's speech subtitles and frames. Part 2 of BV18c1fz2EHv (the same loop with Firtho) was not read; the claim on Firtho rests on the creator's reply. 长风ei's chart names the Epiphany 最后一页; the record has the game's name, 最后一叶. BV1MUUVzZEcX and BV1Z7SwzGEDf are older than the 12-24 update.
- Checked by Gemini (`gemini-4-neon-medium`) through `agy`, all 49 claims against clips, captions, frames, charts and comments: 46 ok, 3 partly, none wrong. Two reworded; the third questioned 劳作群蜂, the client's own name, and stays. Those two read again: one ok, the other questioned only that same name. Four claims reworded after the prose review and a last reading were read again, all ok.
- Prose reader (Claude Sonnet via `claude -p`): 205 units over two runs, one flagged and reworded, none accepted. `pnpm verify` passes.

## 2026-12-30: Bilibili guides on Rex, the Detective, Cinderella and Cynthia II

- 130 candidates. Taken: BV1kQ27zWEbv (I啊对对对I, Rex), BV1NY2FzCE5o (银城攻略事务所, the Detective), BV1d4S7zHEzq (长风ei, Cinderella's 24-second loop) and BV16rmSz5Ego (葫闹, Cynthia II); 56 claims in five languages. 3 declined, one of them from the title and listing alone (`records/community/seen.json`); 123 left unrecorded for a later run. New creator in `watch.json`: 银城攻略事务所.
- Claude Opus 5.6 wrote the claims from captions, frames, the charts, the pinned comments and the creators' replies. 长风ei's 24-second loop replaces that creator's 30-second one on the pages, since a page shows a creator's newest guide per part. 葫闹's guide is older than the 12-24 update.
- Checked by Gemini (`gemini-4-neon-medium`) through `agy`, all 56 claims against video, captions, frames, charts and comments: 48 ok, 8 partly, none wrong. The eight and one more reworded; the three guides concerned (41 claims) read again, all ok. After three claims were reworded for the prose review, the Rex and Detective claims (37) read once more, all ok. One Japanese phrase changed for `check_prose.py` was not read again.
- Prose reader (Claude Sonnet via `claude -p`): 212 units over two runs, four flagged and reworded, none accepted. `pnpm verify` passes.

## 2026-12-29: Bilibili guides on Alf, Bentham, Cynthia II and Cordelia

- 130 candidates. Taken: BV1JcmSzkE3a (南边道友TEIO, Alf), BV1yMS4zxE1S (Bentham), BV1E7UTzRE7o (Cynthia II) and BV1s3URzPEhK (Cordelia; these three 漫语-倾心); 42 claims in five languages. 4 declined, two of them from the title and listing alone (`records/community/seen.json`); 122 left unrecorded for a later run. No new creator.
- Claude Opus 5.6 wrote the claims from captions, frames, charts, the pinned comment and the creators' replies. The captions of BV1s3URzPEhK were unreadable to OCR, so its text comes from Bilibili's speech subtitles and frames. 南边道友TEIO's Alf guide is older than the 12-24 update, which another creator says narrowed Alf's shots after a slide.
- Checked by Gemini (`gemini-4-neon-medium`) through `agy`, all 42 claims against clips, captions, frames and comments: 37 ok, 5 partly, none wrong. Four reworded and read again, all ok; the fifth questioned 提球, the client's own name, and stays. Two claims reworded once more for `check_prose.py` and read again, ok.
- Prose reader (Claude Sonnet via `claude -p`): 174 units, none flagged, none accepted. `pnpm verify` passes.

## 2026-12-29: four more Bilibili guides from the guide watch

- 144 candidates. Taken: BV1ic2jzzEaW (卡比恶灵, builds of all 20 characters), BV1GvSbz1EaA (长风ei, Rex), BV1on27zyEuS (黑礼服え, Red Rose), BV1oBULzGEwe (漫语-倾心, Feys); 62 claims in five languages. 10 declined, one of them from the title and description alone (`records/community/seen.json`); 130 left unrecorded for a later run. No new creator.
- Claude Opus 5.6 wrote the claims from captions, frames, the charts, the pinned comments and the creators' replies. 卡比恶灵's new builds replace that creator's older gear tables on seven pages, since a page shows a creator's newest guide per part. 黑礼服え's Red Rose figures rest on data from before the character's release.
- Checked by Gemini (`gemini-4-neon-medium`) through `agy`, all 62 claims against clips, captions, frames, charts and comments: 56 ok, 6 partly, none wrong. The six reworded, except 雾宁 as the Detective in one team list, which follows the existing records. The three guides concerned (48 claims) read again: 45 ok, 3 partly (that name and two details missing in some languages, both added). After those edits and one from the prose review, 卡比恶灵's and 长风ei's 39 claims read once more, all ok.
- Prose reader (Claude Sonnet via `claude -p`): 293 units over two runs, one flagged and reworded, none accepted. `pnpm verify` passes.

## 2026-12-27: four more Bilibili guides from the guide watch

- 111 candidates. Taken: BV14ZSWzsEjA (葫闹, Red Rose and Cinderella), BV1GfUGzwEpo (南边道友TEIO, the Detective and Tinsley), BV1taUqzdETK (长风ei, Cinderella and Gratia), BV1ZpmZzbEWT (漫语-倾心, Firtho); 63 claims on 9 pages in five languages. 10 declined, nine of them from the title and listing alone (`records/community/seen.json`); 97 left unrecorded for a later run. The four creators added to the watch.
- Claude Opus 5.6 wrote the claims from captions, frames, the pinned comments and the creators' replies. 葫闹's figures come from the corrected charts of the pinned comment, not from the video; 南边道友TEIO's gear advice follows the creator's correction.
- Codex could not start in the sandbox and Gemini's quota was used up, so Claude Sonnet readers, the same model family as the writer, checked all 63 claims against captions, frames, charts and comments: 49 ok, 14 partly, none wrong. Those 14 and four others reworded and 18 read again: 15 ok, 3 partly (ambiguous wording); these three were reworded and not read again.
- Prose reader (Claude Sonnet via `claude -p`): 219 units over two runs, none flagged. `pnpm verify` passes.

## 2026-12-27: four Bilibili guides from the guide watch

- 98 candidates. Taken: BV1awUfzdEn7 (卡比恶灵, Cinderella and Tinsley), BV1L5SuzbELX (黑礼服え, Cinderella), BV1BRSFzuEGq (松鼠游戏小屋, the Detective), BV17BSAzmEkw (艾莱-Aileseryas, Tinsley); 64 claims on 3 pages in five languages. 7 declined (`records/community/seen.json`); 87 left unrecorded for a later run. 松鼠游戏小屋 and 艾莱-Aileseryas added to the watch.
- Claude Opus 5.6 wrote the claims from captions, frames, the pinned comments and the creators' replies.
- Checked by Gemini (`gemini-4-neon-medium`) through `agy`, all 64 claims against the videos and comments: 59 ok, 5 partly, none wrong; the five reworded. Its quota then ran out, so a Claude Sonnet reader checked 18 claims, among them those five, against captions, frames and charts: 16 ok, one wrong (黑礼服え's two basic attacks before the Ultimate serve the enhanced Standard Attack, not the enhanced Charged Attack; Gemini had passed it), one partly. Both fixed, and two small differences between languages; these last edits were compared with the captions by the writer only.
- Prose reader (Claude Sonnet via `claude -p`): 304 units over three runs, 14 flagged for not naming the creator, all reworded, none accepted. `pnpm verify` passes.

## 2026-12-26: four Bilibili guides from the guide watch

- 107 candidates. Taken: BV1n7SKzfE9U (I啊对对对I, Red Rose), BV1J4mXzHEhn (黑礼服え, Cynthia II), BV1qhUVzuE8a (卡比恶灵, Alf and Cordelia), BV1GVUkz5ETf (卡比恶灵, Firtho, Feys and the Detective); 66 claims on 7 pages in five languages. 31 declined (`records/community/seen.json`); 72 left unrecorded for a later run. 卡比恶灵 and I啊对对对I added to the watch.
- Claude Opus 5.6 wrote the claims from captions, speech, frames, the pinned comments and the creators' replies.
- Checked by Gemini through `agy`: the 53 claims from the videos against the video itself, 42 ok, 11 partly, none wrong. Five of the 11 reworded and read again, all ok; one more narrowed to the creator's condition (Red Rose's third gear set) and not read again; the other five kept, since the part in doubt lies elsewhere in the same video. The 13 claims from comments, and two notes that gained a sentence from one, checked against the comment text: 13 ok, 2 partly, both reworded and read again, ok.
- Prose reader (Claude Sonnet via `claude -p`): 270 units, one flagged and accepted (a substat cell whose table header names the creator). `pnpm verify` passes.
## 2026-12-29: both data pins moved (lab e5204866a9, SilverPalaceWiki 441e5d432e)

- `pnpm upstream` reported new game data (e5204866a9, pinned a64e64f80d) and the game text source moved (441e5d432e, pinned 28dd237da4). An unattended run (Claude Opus 5.6) compared every pinned file of both repositories field by field. Lab: the eight files are byte-equal; its commits changed the calculator's own enemy targets and action timing files, which the pipeline does not read. SilverPalaceWiki: six of the seven files and `version.json` are byte-equal; `characters.json` gains six fields per attack (`attack_info`, `blood_type`, `cal_type`, `source_attr`, `source_summary`, `sub_type`), five counts and new `_meta` values, with no existing game value changed. `character_actions/` and `enemy_moves/` are new folders. The pipeline reads none of these additions. The game versions stay 1.0.0.25 and 1.0.0.41.
- The whole pipeline, rerun from an empty cache with its cross-checks, changed only the commit in records and source links; the Systems index and elements pages got the same link change by hand. A script compared every changed file under `src/` and `records/` with its old text after swapping the two commits: 163 files, 1,346 lines, no other change. `lastVerified` stays.
- The prose reader had 0 units to read. `pnpm verify` passes.

## 2026-12-26: enemies and Challenge stats

- Codex generated five editions from SilverPalaceWiki 28dd237da4 (client 1.0.0.41). The source update is a separate change.
- Two independent GPT-6.2 Sol readers checked the records and implementation. The source comparison covered all 102 public templates, 13 with missing stats, all 120 growth rows and 300 stage entries across 156 Challenges. Recomputing from the variant, growth and scale matched all 900 four-place values and 900 panel integers. The five Markdown editions and their built twins matched all 4,500 stage stat cells and 20 non-default multiplier notes.
- Claude Haiku reviewed 220 new or remasked prose units across the edits with no flags. Cold verification passed for 310 pages and their Markdown twins. Local Chromium checks followed the Systems links at 390 and 1440 pixels.

## 2026-12-26: both data pins moved (lab a64e64f80d, SilverPalaceWiki 28dd237da4)

- `pnpm upstream` reported new game data (a64e64f80d, pinned c363fb4df5) and the game text source moved (28dd237da4, pinned fafb3bf4dd). An unattended run (Claude Opus 5.6) compared every file of both pins field by field. Lab: seven of the eight files are equal; `release-talents.json` differs in one `skillReactorAffixes` entry (1003), which the pipeline does not read. SilverPalaceWiki: `motives.json`, `equipment.json`, `reactor.json` and `items.json` are equal; `characters.json` gains three timing fields per attack, `dungeons_wiki_data.json` enemy stats and their scales, none of which the pipeline reads. The game versions stay 1.0.0.25 and 1.0.0.41.
- The whole pipeline, rerun from an empty cache with its cross-checks, changed only the commit in records and source links; the Systems index and elements pages got the same link change by hand. A script compared each changed line under `src/` and `records/` with its old line after swapping the two commits: no other change. `lastVerified` stays.
- The stages' data now gives enemy HP, ATK, DEF and other stats; no page takes them (AGENTS.md, Decisions: enemies have no page).

## 2026-12-25: Challenges, gifts, Reactor rules, Implement slots and access paths from WikiOutput

- Surveyed the pinned `mc-ctrl/SilverPalaceWiki` WikiOutput (fafb3bf4dd, client 1.0.0.41) against the site. Decided for the owner by three advisors (Claude Fable, Gemini via agy, GPT via Codex), all agreeing: a Systems page `challenges` (reward preview only, not the legacy drop table that disagrees in 80 of 156 stages), a Systems page `gifts` and a Gifting Guide on each character page, the Reactor rules on `catalysts` as facts (help text not quoted), the Implement slots on `gear-sets`; no page yet for enemies (no stats, equal resistances, lore text), achievements, tutorials or Thought Experiment (two of three modes dated). The advisors' per-Crisis-Level table on `character-progression` was not added: its character level caps repeat the ascension table, and the team level it also gives has no client word; the Reactor Power cap per Crisis Level is on `catalysts`.
- Claude Opus 5.5 wrote `pipeline/build_wikidata.py` (records `challenges.json`, `acquaintances.json`, `systems.json`; stops on a missing string in any language, a Crisis Level that differs from the unlock text, an unreleased character, a material name that differs from `records/progression.json`), `pipeline/build_systems.py`, the additions to `build_items.py` and `build_pages.py` (also each upgrade material's access paths, 获取途径, from `items.json`), and `scripts/check-systems.mjs` (run by `check-dist.mjs`; tried against three hand edits, each caught). `dungeons_wiki_data.json` added to the pin's files. sp's rendered `/dungeons/` page shows the same stages and preview items (same dataset, a consistency check only).
- Independent check (Claude Sonnet subagent, own scripts against the raw JSON, not the records): 6,650 cells in five languages, no wrong value, name, order or recipient. Fixed on its advice: Implements added to the Challenges description, "repeatable" dropped (Case Review stages have `RepeatSupport` false), "different catalysts per character", the ja gift caveat (得られる絆), the ja Major Case line's nested brackets.
- Prose reader (Claude Sonnet via `claude -p`): 300 units, 4 flagged (the Systems index descriptions listed topics; rewritten with facts), then 5 and 16 units, none flagged. `pnpm verify` passes.

## 2026-12-25: game text read from SilverPalaceWiki's WikiOutput JSON

- The pipeline reads the client text and progression data from the WikiOutput JSON of mc-ctrl/SilverPalaceWiki (the datasets sp.csxylic.com is built from), pinned at commit fafb3bf4 (records/pins.json `sp`, client 1.0.0.41), instead of sp's HTML; `pnpm upstream` section 5 compares the newest WikiOutput commit with the pin. Written by a Claude Opus 5.5 subagent (effort high), reviewed by diff.
- Values unchanged: records/gametext.json and records/progression.json equal the HTML-read records outside the source-naming fields; page text differs only in footnotes, sources and the caveats, which now name 1.0.0.41 on en, zh-tw, ja and ko (zh-cn keeps the lab's 1.0.0.25). The five cited WikiOutput files answer 200 at the pinned commit.
- Prose reader (Sonnet): 34 units, none flagged. `pnpm verify` passes (295 pages).

## 2026-12-25: Motive effects from sp, Deep Motives, Crisis Level per ascension

- Decided for the owner by three advisors (Claude Fable, Gemini via agy, GPT via Codex), all agreeing: Motive effects in en, zh-TW, ja and ko from sp 1.0.0.41's client text (zh-cn stays on the lab), and the Crisis Level each ascension needs on `character-progression`. The advisors would have kept refinements 2–5 of the two Motives sp shows with one level; `mc-ctrl/SilverPalaceWiki` (sp's source, `WikiOutput/motives.json`, client type name 深层动机 and `MaxRefineLevel` 1) and sp's own page (最高共感 1 阶) show they are Deep Motives that stop at refinement 1, so the pages show that level, the type and the highest refinement.
- Claude Opus 5.5 changed `pipeline/build_gametext.py` (sp's refinement spans; silverpalacearchive.com read only for comparison: 0 differences from sp's English), `pipeline/build_progression.py` (Crisis Level read from sp's ascension rows, all 21 characters equal, checked against the lab's `characterBreaks`), `pipeline/build_items.py` and the two read-back checks. The header word is the client's (tutorial text: Crisis Level, 危情等級, 危情等级, クライシスレベル, 위기 등급); sp's own column label (Risk Level, 危機レベル) is not used.
- Independent check (Claude Sonnet subagent, script over all cells): Motive effects 352 × 5 languages match sp (en, zh-TW, ja, ko) and the lab (zh-CN); the Crisis Levels match sp's 21 pages (126 rows) and the lab. Prose reader (Claude Sonnet via `claude -p`): 8 units, none flagged. `pnpm verify` passes.

## 2026-12-25: sp 1.0.0.41

- sp.csxylic.com moved to client data 1.0.0.41 and changed its markup: the footer version sits in a link, paragraphs and tags carry `style` and `data-t`, 本性 cards are `<article>`s with an h3, character rows hold numbers with `formats`, ascension rows read "Lv.20 · 0 → 1" with a 危情等级 column, table cells carry `data-loc-num`. Claude Opus 5.5 fixed `scripts/upstream.mjs`, `pipeline/build_gametext.py` and `pipeline/build_progression.py` to read both forms.
- Full refetch: `records/gametext.json` rebuilt byte for byte. In `records/progression.json` sp now shows Break Exploit nodes 6–10 of Lorin, Captain Kaboom, Cordelia and Tinsley as 50, as the lab does; the 20 `sp` notes and the sentence on those four pages (five languages) are gone.
- Six differences read and kept in the new `records/sp-differences.json`: sp's zh-CN of four catalysts (金榍石, 电锡石, 异火矿, 荧光铀) names the partner catalyst where the lab (1.0.0.25) names its buff, with en, zh-TW, ja and ko unchanged; sp shows one refinement level of 焚尽灰姑娘之谜 and 死体苏生之谜, the lab five. The pages keep the lab's text.
- The lab's data commits since 2026-12-21 touch one pinned file, `release-talents.json` (`skillReactorAffixes`, which no page uses); the pin stays. Notice 388 (fixes) is not page content.
- `pnpm verify` passes; no prose unit to read (only lines removed).

## 2026-12-21: draw rates from the 2026-12-19 studio letter

- Claude Opus 5.5 added the letter's draw rules to `systems/banners` in five languages, each from that language's edition (en 376, zh-tw 375, zh-cn 374, ja 377, ko 378): 5★ base and overall rates of all four banners, the rate that rises from the 66th Revelation, the guarantees, the 200-Revelation pick, and the 90/70 guarantee-counter defect fixed by 2026-12-19. The rate columns moved from the kinds table to a new table. The letter's rewards and planned changes are left out (timed or not yet in the game).
- Independent check (Claude subagent, every changed line against all five letters and the four older banner notices): no wrong value or term; four qualifiers fixed on its advice (the Monologue reset follows any limited 5★ Motive, "standard" 5★ on the en standard rows, the defect fix limited to the affected cases, zh 截至 instead of 前).
- sp.csxylic.com moved to 1.0.0.36: a full refetch rebuilt `records/gametext.json` and `records/progression.json` byte for byte. The lab's data path moved (fe3cdd2bd0 and later) without touching any pinned file; the pin stays.
- `check_prose.py` flagged 期間限定/기간 한정 outside the quoted names and zh 截至; those lines were rewritten (ko 해당 공연·독백의 한정 5성, zh 已修復（2026-12-19公告）). Prose reader (Claude Sonnet via `claude -p`): 58 units, then 10 after the rewrite, none flagged. `pnpm verify` passes.

## 2026-12-19: prose read and fixes for the 2026-12-18 guides

- Claude Opus 5.5 merged `main` into `scout/community` (no conflict) and reran `build_community.py`: the home pages' community row now counts 39 videos.
- By hand: 命座 replaced by 本性 in four zh-tw claim sentences (three of `shuchilaile-detective`, one of `laodong-cinderella-guide`), as the en, ja and ko sentences and the game already say.
- Prose reader (Claude Sonnet via `claude -p`): 206 units, 1 flagged: the Morgane tip at 117 s restated her role reason at 4 s; it now says only what the reason lacks (her buffs chiefly raise the main damage dealer's 谐振 crit rate and crit damage). None accepted. Codex (gpt-6.2-sol) reviewed the change: all community pages match the generator's output, the home rows match the index; on its advice the Firtho note's zh-tw 本性 sentence was made unambiguous. Second pass: 5 units, none flagged. `pnpm verify` passes.

## 2026-12-18: community watch, three guides

- Unattended run of the guide watch: 39 candidates; 3 taken, 10 declined in `records/community/seen.json`, 26 left to wait (月见黑black's 22-minute tier list BV14hUAzbE4t among them, deferred for the run's budget).
- Taken: 丸子's Morgane guide (`wanzi-morgane`, 23 claims) and Bentham guide (`wanzi-bentham`, 13 claims), 树池来了's Detective direct-damage guide (`shuchilaile-detective`, 18 claims). Each was read from 1080p frames every 3 s (downloaded with `yt-dlp` in 5 MB ranges, since `bili-dl` is refused in the sandbox), Qwen3-ASR speech, description and creator comments. Claude Opus 5.5 subagents wrote the claims, one per video.
- Checked by Claude Sonnet subagents, one per video, which wrote none of the claims and read the frames, the speech and the comments around every claim: Gemini through `agy` had hit its quota (429) and Codex could not start in the sandbox. Of 54, 48 ok and 6 partly, none wrong. Claude Opus 5.5 settled the six: dropped Bentham's "only for players who like her" (not on screen) and the Motive name the writer gave for Cinderella's signature (the creator names none); her combo-bar rotation no longer labelled 本性1 (the bar opens with Tactical Assault and Ultimate, which the creator ties to 本性3), noted instead; Morgane's support comparison says only what the subtitle says; the reason given for her entry order removed (the creator gives none).
- By hand: まだ, 아직 and "yet" removed from one Detective rotation note for `check_prose.py`; `wanzi-bentham` server set to unknown (公测 names no server), as for `wanzi-morgane`.
- Not run: the prose reader, refused by the sandbox (`node scripts/prose-review.mjs run`). `pnpm verify` fails only on the 80 pages whose units the ledger lacks. The home pages' community row (34 videos, now 39) left for an attended session.

## 2026-12-18: prose read for the community watch branch

- Claude Opus 5.5 merged `main` into `scout/community` (no conflict) and reran `build_community.py`: the home pages' community row now counts 36 videos. Prose reader (Claude Sonnet via `claude -p`): 280 units of the 2026-12-16 guides and the home row, none flagged, none accepted. `pnpm verify` passes.

## 2026-12-17: community watch, no guide taken

- Unattended run of the guide watch: 24 candidates; none taken, 3 declined in `records/community/seen.json` (a collection route, a count of launch pull resources, a reputation-reward route), 21 left to wait.
- Not taken: the run's sandbox refused the video download (`bili-dl`) to the agent and its subagents, so no guide could be read frame by frame. Three were chosen and their description and creator comments read: 月见黑black's tier list (BV14hUAzbE4t), 丸子's Morgane guide (BV191UKz1ERq), 春风满马's team guide (BV1nuCQzgEvp); they wait unrecorded for a run that can download.
- Not run: the prose reader, refused by the sandbox as before. `pnpm verify` fails only on the units of the 2026-12-16 run that the ledger lacks; this run changed no page.

## 2026-12-16: community watch, two guides

- Unattended run of the guide watch: 19 candidates; 2 taken, 5 declined in `records/community/seen.json`, 12 left to wait.
- Taken: 午觉已到's five low-cost characters (`wujiaoyidao-free-characters`, 23 claims) and 凉夏喵's Cinderella guide with a role note on every character (`liangxiamiao-cinderella`, 44 claims). Each was read from 1080p frames every 3 s, Qwen3-ASR speech, description and creator comments; names and numbers from the burned-in subtitles and game screens. Claude Opus 5.5 subagents (effort high) wrote the claims, one per video.
- Checked by Gemini through `agy`, which got each video in 60-second chunks and judged every claim: of 67, 51 ok and 16 partly, none wrong. Claude Opus 5.5 settled each partly claim: 4 reworded (the Detective's combo named as the one on screen, 馨西亚二世's bar filled by Skill or Ultimate, 摩戈's "easy to play" dropped as a pun on her wheelchair, 格林's fourth slot a survival character and an unconfirmed "performs well" dropped); 12 kept, because the missing part lies across a chunk boundary and the neighbouring chunk confirms it.
- Not run: the prose reader, because the run's sandbox refuses `node scripts/prose-review.mjs run`. `pnpm verify` fails only on the 80 pages whose new units the ledger lacks. The home pages' community row (34 videos, now 36) is left for an attended session, since an unattended run may not change it.

## 2026-12-16: main merged into the community watch branch

- Claude Opus 5.5 merged `main` (game data pin c363fb4) into `scout/community`. Only this log conflicted; both entries kept. `build_community.py` rerun on the merged records: the home pages' community row now counts 34 videos.
- Prose reader (Sonnet): 371 units, 7 flagged, all in the new Tinsley and Cinderella claims; fixed in the records, none accepted. The note on the Cinderella team with Tinsley as suppressor removed (it repeated the label); "as in the creator's table" dropped from the six Tinsley 本性 bases; the ja and ko basis of the value Motive pick reworded; the pinned-comment tip now names only the three other characters it adds, since every gain row already gives the 0% and 10% resistances. Second pass: 10 units, none flagged. `pnpm verify` passes.

## 2026-12-16: community watch, three guides

- Unattended run of the guide watch: 88 candidates; 3 taken, 69 declined in `records/community/seen.json`, 16 left to wait.
- Taken: 丸子's Tinsley guide (`wanzi-tinsley`, 23 claims), 梦轩dada's team guide (`mengxuan-teams`, 45 claims), 黑礼服え's beginner-banner five-stars (`heilifu-starter-five-stars`, 28 claims). Each was read from 1080p frames, Qwen3-ASR speech, description and creator comments. Claude Opus 5.5 subagents wrote the claims, one per video.
- Checked by Gemini through `agy`, which got each video in 60-second chunks and judged every claim. Of 96, 65 were ok, 31 partly, none wrong. A writer settled each partly claim against the frames: 8 fixed, 23 kept, most because the missing part comes just after a chunk's end.
- By hand, for `check_prose.py`: two sign-in clauses removed, the table-gauge clause removed from six Tinsley gain bases ("does not say"), and three hedge words reworded.
- Not run: the prose reader, because the run's sandbox refuses `node scripts/prose-review.mjs run`. `pnpm verify` fails only on the 76 pages whose new units the ledger lacks.

## 2026-12-16: game data pin moved to c363fb4

- `pnpm upstream` reported new game data (c363fb4df5, pinned 79cfe5bbc9) and the PlayStation 5 FAQ notice changed in five languages.
- The FAQ notice: title and text equal, in every language, to the copy the Systems pages were written from (cached 2026-12-14); only its server time differs. The manifest had no hash for it, so the line was the missing record, not a change.
- The pin: none of the eight data files the pages read changed between the two commits (the lab changed only a character's combo data, which no page uses); `meta.json` still gives 1.0.0.25. The pipeline, rerun at the new pin, changed nothing but the commit in the source links; the hand-written Systems index and elements pages got the same link change.
- `pnpm verify` passes.

## 2026-12-15: character progression, talents and the passive skill

- Design reviewed by Fable, Codex (`gpt-6.3-astra`) and Gemini (`gemini-4-carbon-medium`): all three put base stats, level-up EXP and 盎司, ascension and skill level-up costs in this release and skill multipliers later. Talents went in with sp.csxylic.com's talents pages as the second source, and the shared tables went on two Systems pages (owner, 2026-12-15). Gemini found the passive skill missing from last release's Skills sections; it is added.
- Built by a Claude Opus 5.5 subagent (effort high): `pipeline/build_progression.py`, `records/progression.json`, `scripts/check-progression.mjs`; on the 20 character pages Base stats, the passive skill, Talents, and Ascension and skill materials; Systems pages `character-progression` and `upgrade-materials`; five languages. New fetches: 24 to sp.csxylic.com (21 talents pages, 3 items), 1 to GitHub (`release-talents.json` at the pin). The build stops on any difference between the sources: HP, ATK and DEF at all 80 levels of all 21 forms equal the lab's `rawBase` × `characterGrowth`, rounded half up; the pre-ascension rows are computed that way and footnoted.
- By hand: the lab's world level per ascension removed (no source says which ascension it belongs to); "one concentrate for each element" and two pointer sentences removed; the class columns cite release-roster.json; the progression caveat rewritten; a Total row with one cell too many fixed.
- Sources disagree once: Break Exploit talent nodes 6–10 of Lorin, Captain Kaboom, Cordelia and Tinsley are 50 in the lab and 0.50% on sp; the pages show 50 and say so.
- Independent check (Claude Opus 5.5, effort high, own scripts, 15 fresh sp requests): 6 forms in five languages and both Systems pages in full. No wrong number; findings above fixed. Not checked: 12 material names and the Victim and Witness class materials, whose sp pages were outside the sample.
- Prose reader (Sonnet): 246 then 15 units; 7 rewritten, 4 Systems index descriptions accepted. `pnpm verify` passes (295 pages). Rex in English and Traditional Chinese, the progression page and the zh-tw materials page checked in a browser.

## 2026-12-15: skills, 本性, Motives, gear sets and catalysts

- Text from the game client 1.0.0.25: en, zh-tw, ja and ko as sp.csxylic.com publishes each language's edition, zh-cn from the lab's Simplified data at 79cfe5b; English Motive effects from silverpalacearchive.com; zh-tw Motive effects are the lab's Simplified text in OpenCC s2tw characters. Sources surveyed and rejected are in `SOURCES.md`. Fetches: 139 to sp.csxylic.com, 76 to the archive, at least 1.3 s apart.
- Built by a Claude Opus 5.5 subagent (effort high): `pipeline/fetch_gametext.py`, `build_gametext.py`, `build_items.py`, `records/gametext.json`, `scripts/check-gametext.mjs`; Skills and 本性 sections and a Class row on the 20 character pages; Systems pages for the 72 Motives, 16 gear sets and 21 catalysts, in five languages. 34 client plural templates resolved to the word the game shows. The Detective's two forms have the same skill and 本性 text in every language, so the page has one table.
- Independent check (Claude Opus 5.5, effort high, own scripts, fresh fetches): 5 characters in full plus 11 more, 8 Motives at all five refinements, 4 gear sets and 7 catalysts, in five languages: no wrong or missing text. Two whitespace differences accepted: runs of three or more line breaks shown as one paragraph break, and a catalyst's line breaks joined with spaces in a table cell. The 79 places where en, ja or ko writes a number as a word were confirmed as the client's own wording.
- By hand: gear sets 14–16 kept in the one table (no source groups them as Implements); a Rarity row cites the lab in each Motive table; the zh-tw Motive caveat names the Simplified source.
- Prose reader (Sonnet): 1,042 then 37 units; 17 community descriptions and 2 footnote notes accepted, the zh-tw Motive caveat rewritten. `pnpm verify` passes (285 pages). Rex, the zh-tw Detective and the Motives page checked in a browser.

## 2026-12-15: community section (社群攻略)

- Guides: 31 Bilibili videos by 21 creators, published 2026-12-12 to 2026-12-14 (two days before launch and on launch day); 1,530 claims on 22 guide pages (20 characters, the Detective and a beginner page) plus the index and the tier list, in five languages. Pages show each creator's newest guide per subject, so 1,338 claims appear. Five candidates were declined (`records/community/seen.json`): one made on the closed test build, a first impression, a review, a joke video and a collection route.
- Each video: burned-in subtitles read from frames by GPU OCR, speech by recognition, description, pinned comment and the creator's replies read by `pnpm scout read`; claims written by Claude Opus 5.5 subagents (effort high), one per video.
- Checked by Gemini (`gemini-4-neon-medium` through `agy`), which watched each video and judged every claim: of 1,533, 1,329 ok, 189 partly, 15 not checked, none wrong. Every claim not judged ok was settled against the frames by a Claude Opus 5.5 subagent (effort high): fixed, kept with the reason the checker was wrong, or dropped. Most fixes restored a creator's condition or strength ("for the creator", "can"), aligned the four languages, or corrected a pronoun to the gender the game's own introductions give.
- By hand: the Detective's tier claims carry no form, so each creator's rating is one row; one creator's three tier values in a character overview were removed from the tier list (they rate three characters, not a list) and stay in that creator's sentences; substat labels corrected in two guides. Combat-style names follow the 12-12 notice 偵探實戰手冊・二; styles it does not name keep the creator's Simplified name.
- Names with no official edition (Motives, sets, catalysts, some styles) are kept in Simplified Chinese.
- 56 claims with "as of now" words (目前, まだ, 아직, for now) reworded to name version 1.0 and one sign-in-reward claim removed, by a Claude Opus 5.5 subagent (effort high); four sign-in clauses dropped from other claims. Ten claims that said what a creator left unstated ("gives no test conditions", "for reference only") reworded by hand, and one tip that repeated a stat cell removed.
- Prose reader (Claude Sonnet via `claude -p`): 4,617 units, then 130 rewritten; 59 flagged. 16 rewritten (the claims above); 43 accepted: answer lines and the section index's table header and home row, which name the set of guides, its count and the topics players search by, and caveats whose creator names the reader's extract masks.
- `pnpm verify` passes (235 pages).

## 2026-12-15: Systems section (系統)

- Seven hand-written pages in five languages (index, combat, elements, banners, Truthfinder's Warrant, servers and accounts, system requirements), from the official notices: Field Manuals I and II, the two launch banner notices, the warrant notice, the launch FAQ and the PlayStation 5 FAQ. English written first; zh-tw, ja and ko each written by an Opus agent from its own language's editions, zh-cn from the zh-cn editions where they exist and from zh-tw by OpenCC with the Simplified terms of the combat edition notice and the game data where not.
- Left out: the Warrant's sale and period dates (time-limited), and the beta-test-only mechanics of the Combat Edition notice.
- Independent check (Opus, read-only): 97 claims per language against each page's notices in its language and in English: 0 wrong, 9 fixed (rates tied to the two launch banners, 當期 kept, standard-pool exclusion named per item, "third-party accounts such as Google or Facebook", "usually" on the combat styles, a caveat that no cited notice gave, index sources). One inferred word ("real-time") removed before the check. The Korean launch FAQ's Windows 10 21H2 against 22H2 in the other four editions is stated on the requirements page.
- Prose reader (Sonnet): 19 flags, 11 fixed by rewording; 5 index descriptions and 3 earlier Japanese community descriptions accepted. `pnpm verify` passes (270 pages).

## 2026-12-30: review of the community batch before merging

Claude Opus 5.6 corrected the batch from its records, the game data and two reviews by GPT-6.2 Sol. No video was opened again. Three sentences and the Feys-to-Firtho swap came from replies without ids and were removed, with Alf's old skills list and the third Red Rose set at 562 s. The three Cynthia II gains at 603 s now carry the source's test conditions. `build_community.py` names servers in a summary only when every guide's server is known. The second review compared the repaired rows with the records in all languages and corrected "uptime" in Japanese and Korean. The December 30 Rex, Detective, Cinderella and Cynthia II entry records one Japanese phrase that changed after the last source check.
