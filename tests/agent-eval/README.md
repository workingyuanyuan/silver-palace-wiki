# Agent test

Checks whether an agent with only a fetch tool answers questions about the game better from this site than from the official site and guide sites.

## Files

| File | Role |
| --- | --- |
| `questions.json` | The questions with the expected answer, the qualifier that is easy to miss, and the page that holds them. 13 questions in the site's five languages; q11-q13 ask the community section |
| `fetch.mjs` | The fetch tool given to the agent. Modelled on the MCP reference Fetch server: main-article extraction, Markdown output, 5,000 characters per call, `start_index` to continue. Every call is logged to `runs/<run>.log` |
| `results/<date>/` | Answers and fetch logs of each recorded run |

## How to run

1. Build the site with a local address and serve it:

```
SITE_URL=http://127.0.0.1:4410/silver-palace-wiki pnpm build
pnpm preview
```

2. Give a fresh agent the questions (without the expected answers), the fetch command below as its only source, a start URL, and a budget of 3 fetches per question.

```
node tests/agent-eval/fetch.mjs --run <run-name> --q <question-id> <url> [start_index]
```

Start URL for this site: `http://127.0.0.1:4410/silver-palace-wiki/` (another port works when 4410 is taken: build and serve with the same one). Start URL for the baseline: `https://silverpalace.elementagames.com/zh-tw/news` (TODO: choose the baseline sources when the questions are written).

3. Score each answer against `questions.json`: pass needs the answer and the qualifier; partial is one of the two or an unverified inference; fail is a wrong or missing answer.

4. Run `pnpm verify` afterwards so that `dist/` carries the public address again.

## Search test

Checks whether an agent that starts from a question, with no URL, finds this site. It runs on the live site once its pages are indexed. It is a record, not a gate for publishing.

1. Give a fresh agent the questions from `questions.json` (without the expected answers, and without this site's name or address), a web search tool, and the fetch command above as its only way to read a page. No start URL.
2. Record the search tool, the queries the agent made and its answers. The fetch log holds the URLs it read.
3. Score each question: pass needs a page of this site among the pages read, and the answer with its qualifier. Record "not found" when no page of this site was read.
4. For each miss, find the cause: the page is not indexed (sitemap, links, `robots.txt`); it is indexed but not chosen (the question's words are not in its title or headings, it has nothing the source lacks, nothing links to the site); or it was read and the qualifier was lost.

## Results

2026-12-15, before the first publish. Questions and expected answers written by the agent that built the site (Claude Opus 5.5); readers: Claude Sonnet 5.5 subagents, one run each, local serving (`scripts/preview.mjs`), 3 fetches per question, fetches counted from the logs in `results/2026-12-15/`.

| Run | Pass | Partial | Fail | Fetches |
| --- | --- | --- | --- | --- |
| Original sources (official site from its news list, Bilibili search) | 0 | 0 | 13 | 8 |
| Site | 7 | 6 | 0 | 16 |
| Site, q02 and q11 again after the fixes below | 1 | 0 | 1 | 6 |

- Original sources: the official site's pages return no text without JavaScript, and Bilibili's search page gives only video titles, so no question could be answered.
- Site, partial: q04, q05, q06 and q08 gave the answer without the qualifier that the page they read states (in the body or the caveat); q02 found its qualifier only on a page fetched for another question; q11 lacked "each list has its own scale", which only the tier list's caveat said.
- Fixed: `llms.txt` now says that progress is shared across platforms within one server (q02 passed on the rerun); every community guide page's caveat now says that a tier counts only on its creator's own scale.
- Rerun q11 failed: the reader spent its fetches on the community index past its first 5,000 characters and a guessed URL, and did not open the tier list it had seen linked.
