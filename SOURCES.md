# Sources

What each source allows, how it is read, what the pages take from it and how that was checked. Read 2026-12-14 unless dated otherwise.

| Source | Fetching and reuse | Taken |
| --- | --- | --- |
| Official site, global (`silverpalace.elementagames.com`), its notice API (`/server/index.php/home/news_list` and `news_detail`, `lang` = `en-us`, `zh-tw`, `zh-cn`, `ja-jp`, `ko-kr`) | `robots.txt`: `User-Agent: *` with an empty `Disallow`; no `Content-Signal`. The notices are Elementa's text: facts only. A notice's address is `/<lang>/newsDetail?id=<n>`; one notice has a different id in each language (`records/notices.json`) | Elementa as the company (the Korean announcement: its own development), genre, engine, launch time (UTC+8; JST and KST in the Japanese and Korean editions), platforms, servers, cross-platform progress (launch FAQ); banners, their kind, characters, end times in server time, rates and guarantees (banner notices); element names in each language (Detective's Field Manual I) |
| Official site's text file `s.elementagames.com/uploads/activity_text/<site id>/prod/<lang>/latest.json` | The roles page loads it; the host has no `robots.txt` (404). Character text is Elementa's: shown as given in each language's own edition, never rewritten (owner, 2026-12-14) | Each character's name, occupation, epithet, quote and introduction; the introduction and quote as blockquotes |
| Character art, `silverpalace.elementagames.com/_nuxt/char_2d_img_<n>.<hash>.png` (the roles page, portrait file of each pair) | Same host as above. Art: shown whole, credited in `art`, removed when Elementa asks (owner, 2026-12-14). Resized to 560 px WebP | One figure per character form; the home key visual |
| `AmicBeam/silver_palace_lab` (GitHub), `packages/engine/src/data/{meta,release-roster,characters,characterBanners,release-motives,release-suits,release-catalysts}.json` at the commit in `records/pins.json` (game data 1.0.0.25) | No licence file; the data is the game's, read for facts only, no copy of a file committed (`cache/` only; `records/` keep the names and values the pages use). The repository is a damage calculator; no page names or links the tool beyond the footnote that cites its data file | Rarity and element of each released character (footnote `[^1]` on every page that shows them); which roster characters are released; the Simplified names of Motives, gear sets and catalysts that community claims resolve against (`records/community-terms.json`) |
| Official preview stream, YouTube `t19eDFMaD4Y` | Frames read once to design the look; no frame, text or sound reused or kept in the repository | Nothing on any page |
| Not used | | Mainland site `silverpalace.leyuansu.com` (`robots.txt` allows all; not read for facts yet); game8.jp (`robots.txt` refuses AI crawlers); kamigame.jp (Japanese voice actors only); `mc-ctrl/SilverPalaceAssets`, which the lab names as its upstream (404) |

## How the data is read

- `pipeline/fetch_official.py` fetches the notices, `latest.json` and the art into `cache/`, and the pinned lab files. `pipeline/build_records.py` matches the official roster (`characters.<n>`) with the lab's released roster by the Simplified Chinese name or title: the Detective's two official entries (two forms) make one record; Bunsen (roster index 21) is on the official roster but not in the released roster of 1.0.0.25, so it has no page.
- Rarity and element rest on the lab data alone. Element names come from the official field manual notice; `records/terms.json` maps the data's Simplified names to them.
- The official text keeps its own spelling in each language, including quirks: Bentham is ベリンダ in Japanese; the English roster writes "Bunsen | Sanitiser" with a bar where the others use parentheses; the zh-TW quote of Cinderella differs between the site's script bundle and `latest.json`, and `latest.json` is used.
- Banner periods are server time, which differs on each of the four servers; the launch time is 11:00 UTC+8, which the Japanese and Korean editions give as 12:00 JST and KST.
- The version calendar notice (id 208 in English, 2026-12-12) is two images: it dates the banners of 2027-01-04 and 2027-01-25 and the characters they bring. Held in `upstream/held.json`: announced characters and banners go on fact pages once they are in the game (owner, 2026-12-14).

## Notes on names and roles

- No cited notice calls Elementa the publisher: the English announcement calls it a brand, the Korean one says it developed the game. The pages call it the company (개발사 in Korean).
- The Simplified Chinese edition has no announcement or field manual: the zh-cn home page cites the Traditional Chinese announcement, and its element names are the game data's Simplified names (no caveat gives them as an edition's names).
- The version number 1.0 is named by the Truthfinder's Warrant notice (en 280), cited on the version pages.
