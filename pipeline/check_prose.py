"""Flag wording kept out of the visible text (owner, 2026-11-21).

Usage: python3 -I pipeline/check_prose.py <page.md> [...]
Pages in every language; Simplified Chinese (zh-cn/) is checked with the Chinese patterns.
Checks the body only (the frontmatter may name sources). Exit code 1 when a page has a hit.
Each hit is one of:
  SOURCE   the prose names a source; the page notes name it. Allowed only where two sources
           disagree on something a reader acts on; a fact from one secondary source alone
           carries a footnote, whose note line is not checked. Not checked under community/,
           whose prose names the creator of each judgment (../COMMUNITY.md).
  HEDGE    a disclaimer: what is unknown, unannounced, not stated, or true "as of" a date.
  TIMED    time-limited content: events, sales, sign-ins, compensation, pre-downloads.
  SERVER   a server's name or a region label beside a date. The global service has four
           servers, each with its own "server time"; say so once, on the page that describes
           the servers (add that page to ALLOW with the reason), not beside each date.
  SELF     a sentence about the site or the page instead of the game: who runs the site, what
           it covers, how many pages a section has. The header's "unofficial" label and
           llms.txt say it is unofficial; the description says what the page is about.
With no argument (as in `pnpm verify`), checks every page. Text the page quotes as given is
left out before matching: a blockquote line, a link's text read without its address, a
link to a guide video with its text (the title or creator as published; community/), and a
name in 「」 or 『』. Footnote lines are not checked.
The game's own text from records/gametext.json (skill, 本性, Motive, gear set and catalyst names
and texts, professions) is left out too, on the pages that show it, as those pages write it
(pipeline/build_gametext.py page_texts and inline): a client string may say anything (限时 …).
A line that must keep a hit carries no marker: rewrite it instead, or add the page to ALLOW
below with the reason.
"""
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_gametext import inline, load_record, page_texts  # noqa: E402

GAMETEXT = load_record()
REC_LANG = {'': 'en', 'zh-tw/': 'zh-TW', 'zh-cn/': 'zh-CN', 'ja/': 'ja', 'ko/': 'ko'}

PATTERNS = {
    'SOURCE': [r'(?-i:NGA)', r'Enka', r'HoYoWiki', r'HoYoLAB', r'Prydwen', r'Game8', r'Fandom', r'wiki\.gg', r'官方公告', r'公告(稱|只|中|寫|列|提到|未)', r'official notices?',
               r'notices? (say|says|name|names|list|lists|use|uses|call|calls)', r'the game data (list|lists|show|shows|give|gives)',
               r'遊戲資料(列|顯示|中|寫)', r'according to', r'根據', r'記載'],
    'HEDGE': [r'截至', r'目前', r'尚未', r'未公布', r'沒有公告', r'未說明', r'未提及', r'不明', r'未知',
              r'\bas of\b', r'up to 20\d\d', r'not (yet )?(announced|stated|confirmed|known)', r'\bunknown\b',
              r'no (official )?notice', r'unverified', r'(?<!版)本頁', r'this page'],
    'TIMED': [r'補償', r'預先下載', r'預下載', r'簽到', r'限時', r'登入活動', r'compensation', r'pre-?download',
              r'limited-time', r'sign-in', r'log-in event', r'過期', r'expire'],
    'SERVER': [r'Americas', r'（Asia', r'\(Asia', r'Asia 伺服器', r'Asia server', r'Europe ?(伺服器|server)', r'HK,MO,TW'],
    'SELF': [r'本站', r'this site', r'not run by', r'(並非|不是|非).{0,12}(經營|營運|官方網站)',
             r'(?<![第前後0-9])([2-9]|[1-9][0-9]+|[二三四五六七八九十兩][一二三四五六七八九十]*) ?頁', r'\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|[0-9]+) pages\b'],
}
# Added for Japanese (ja/) and Korean (ko/) pages, which are also checked with PATTERNS.
PATTERNS_JAKO = {
    'SOURCE': [r'によると', r'によれば', r'公式(お知らせ|告知|発表|の発表)', r'お知らせ(では|に(よ|記|書))', r'ゲームデータ(によ|に記|が示)',
               r'に記載', r'에 따르면', r'에 의하면', r'공식 (공지|발표)', r'공지(에서는|에 (따르|의하|적))', r'게임 데이터(에 (따르|의하|적)|가 보여)'],
    'HEDGE': [r'未確認', r'未発表', r'未定', r'現時点', r'時点で', r'現在', r'まだ', r'明らかになっていない', r'分かっていない',
              r'わかっていない', r'記載(が|は)ない', r'言及(が|は)ない', r'このページ', r'本ページ',
              r'확인되지 않', r'확인된 바', r'알 수 없', r'알려지지 않', r'불명', r'미정', r'아직', r'현재', r'시점(에서|으로|까지)',
              r'발표되지 않', r'공개되지 않', r'언급(이|은) 없', r'이 페이지', r'본 페이지'],
    'TIMED': [r'補填', r'お詫び', r'事前ダウンロード', r'ログインボーナス', r'ログイン(イベント|キャンペーン)', r'期間限定', r'有効期限', r'期限切れ',
              r'점검 보상', r'보상 지급', r'사전 다운로드', r'출석', r'기간 한정', r'로그인 이벤트', r'만료'],
    'SERVER': [r'Asia ?サーバー', r'アジアサーバー', r'アメリカ', r'Asia 서버', r'아시아 서버', r'아메리카'],
    'SELF': [r'このサイト', r'当サイト', r'本サイト', r'運営(する|して|では)', r'(?<![0-9])([2-9]|[1-9][0-9]+) ?ページ', r'이 사이트', r'본 사이트', r'운영하지', r'(?<![0-9])([2-9]|[1-9][0-9]+) ?개 페이지'],
}
# Pages that use a pattern on purpose, each with the reason.
ALLOW = {
    # The launch version page names the four servers once, with the fact that they share no data.
    'versions/1-0.md': {'SERVER'},
    # The servers page names the four servers in its table: it is the page that describes them.
    'systems/accounts.md': {'SERVER'},
}


def own_text(line):
    """A body line without the text it quotes as given (see the docstring)."""
    if line.lstrip().startswith('>'):
        return ''
    line = re.sub(r'\[[^\]]*\]\(https://www\.bilibili\.com/[^)\s]*\)', '', line)  # a guide video's title or creator, as published
    line = re.sub(r'\[([^\]]*)\]\([^)\s]*\)', r'\1', line)  # a link: its text
    return re.sub(r'「[^」]*」|『[^』]*』', '「」', line)


def body_of(text):
    m = re.match(r'---\n.*?\n---\n', text, flags=re.S)
    return text[m.end():] if m else text


def check(path):
    norm = path.replace(os.sep, '/')
    rel = re.sub(r'^.*?src/content/docs/(zh-tw/|zh-cn/|ja/|ko/)?', '', norm)
    allowed = set(ALLOW.get(rel, set()))
    if rel.startswith('community/'):
        allowed.add('SOURCE')  # the community section's prose names its creator: the attribution is the fact (../COMMUNITY.md)
    jako = re.search(r'src/content/docs/(ja|ko)/', norm) is not None
    prefix = re.search(r'src/content/docs/(zh-tw/|zh-cn/|ja/|ko/)?', norm)
    game = [inline(t) for t in page_texts(rel[:-3], REC_LANG[prefix.group(1) or ''], GAMETEXT)] if prefix else []
    game = sorted(set(game), key=len, reverse=True)
    hits = []
    for n, line in enumerate(body_of(open(path, encoding='utf8').read()).split('\n'), 1):
        if re.match(r'\[\^\w+\]:', line):
            continue
        for t in game:
            if t in line:
                line = line.replace(t, '')
        line = own_text(line)
        for kind, pats in PATTERNS.items():
            if kind in allowed:
                continue
            for p in pats + (PATTERNS_JAKO[kind] if jako else []):
                m = re.search(p, line, flags=re.I)
                if m:
                    hits.append(f'{kind:6} {path}:{n}: "{m.group(0)}" in: {line.strip()[:90]}')
                    break
    return hits


if __name__ == '__main__':
    bad = False
    paths = sys.argv[1:] or sorted(str(f) for f in pathlib.Path('src/content/docs').rglob('*.md'))
    for path in paths:
        hits = check(path)
        for h in hits:
            print(h)
        if not hits and sys.argv[1:]:
            print(f'ok     {path}')
        bad = bad or bool(hits)
    sys.exit(1 if bad else 0)
