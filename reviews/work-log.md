# Work log

Who wrote and checked what. Newest first.

## 2026-12-15: community section (社群攻略)

- Guides: 31 Bilibili videos by 21 creators, published 2026-12-12 to 2026-12-14 (two days before launch and on launch day); 1,530 claims on 22 guide pages (20 characters, the Detective and a beginner page) plus the index and the tier list, in five languages. Pages show each creator's newest guide per subject, so 1,338 claims appear. Five candidates were declined (`records/community/seen.json`): one made on the closed test build, a first impression, a review, a joke video and a collection route.
- Each video: burned-in subtitles read from frames by GPU OCR, speech by recognition, description, pinned comment and the creator's replies read by `pnpm scout read`; claims written by Claude Opus 5.5 subagents (effort high), one per video.
- Checked by Gemini (`gemini-4-neon-medium` through `agy`), which watched each video and judged every claim: of 1,533, 1,329 ok, 189 partly, 15 not checked, none wrong. Every claim not judged ok was settled against the frames by a Claude Opus 5.5 subagent (effort high): fixed, kept with the reason the checker was wrong, or dropped. Most fixes restored a creator's condition or strength ("for the creator", "can"), aligned the four languages, or corrected a pronoun to the gender the game's own introductions give.
- By hand: the Detective's tier claims carry no form, so each creator's rating is one row; one creator's three tier values in a character overview were removed from the tier list (they rate three characters, not a list) and stay in that creator's sentences; substat labels corrected in two guides. Combat-style names follow the 12-12 notice 偵探實戰手冊・二; styles it does not name keep the creator's Simplified name.
- Names with no official edition (Motives, sets, catalysts, some styles) are kept in Simplified Chinese.
- 56 claims with "as of now" words (目前, まだ, 아직, for now) reworded to name version 1.0 and one sign-in-reward claim removed, by a Claude Opus 5.5 subagent (effort high); four sign-in clauses dropped from other claims. Ten claims that said what a creator left unstated ("gives no test conditions", "for reference only") reworded by hand, and one tip that repeated a stat cell removed.
- Prose reader (Claude Sonnet via `claude -p`): 4,617 units, then 130 rewritten; 59 flagged. 16 rewritten (the claims above); 43 accepted: answer lines and the section index's table header and home row, which name the set of guides, its count and the topics players search by, and caveats whose creator names the reader's extract masks.
- `pnpm verify` passes (235 pages).
