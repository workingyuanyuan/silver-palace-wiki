"""Write the Motive, gear set and catalyst pages in every language from records/gametext.json.

Usage: python3 -I pipeline/build_items.py   (after pipeline/build_gametext.py)

Reads records/gametext.json, records/terms.json and records/pins.json;
writes src/content/docs/[<lang>/]systems/{motives,gear-sets,catalysts}.md. Never edit those pages
by hand: change a record or a template (T) and run this again. The Systems index and the other
Systems pages are hand-written; src/sidebar.json `systems` is kept by hand.

Game text is shown as given (AGENTS.md, Decisions): names and effects in 「」, on one line in a
table cell. Motives under their rarity, catalysts under their element (one table each: a single
long table of game text is what a readability-style extractor keeps instead of the page). Sources, one footnote each: on en, zh-TW, ja and ko each Motive's, gear set's and
catalyst's sp.csxylic.com page (names; gear set and catalyst effects), on en each Motive's
silverpalacearchive.com page (effects); everything else, and every text on zh-CN, the pinned game
data file.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_gametext import inline  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / 'src' / 'content' / 'docs'
DIRS = {'en': '', 'zh-TW': 'zh-tw', 'zh-CN': 'zh-cn', 'ja': 'ja', 'ko': 'ko'}
LAB = 'https://github.com/{repo}/blob/{commit}/{path}/{file}'
VERIFIED = '2026-12-15'
DESC_MAX = {'en': 110, 'zh-TW': 70, 'zh-CN': 70, 'ja': 70, 'ko': 90}  # src/lib/site.mjs LOCALES

T = {
    'en': {
        'applies': 'Version 1.0', 'rarity': 'Rarity', 'stars': '{r}★', 'cls': 'Class', 'passive': 'Passive', 'refine': 'Refinement', 'effect': 'Effect',
        'm_title': 'Motives', 'm_desc': 'The {n} Motives of Silver Palace at version 1.0: {r5} 5-star, {r4} 4-star and {r3} 3-star.',
        'm_caveat': "Each refinement level gives the passive its own numbers; the passive's name is the same at every level.",
        's_title': 'Gear sets', 's_desc': 'The {n} gear set effects of Silver Palace at version 1.0; {k} of them depend partly on a stat threshold.', 's_col': 'Gear set',
        's_caveat': 'The gear set names and effects are quoted from game client version 1.0.0.25.',
        'c_title': 'Catalysts', 'c_desc': 'The {n} catalysts of Silver Palace at version 1.0: {per}.', 'c_col': 'Catalyst', 'el': 'Element',
        'c_caveat': 'The catalyst names and effects are quoted from game client version 1.0.0.25.',
        'per': '{k} {el}', 'per_any': '{k} for any element', 'join': ', ', 'last': ' and ',
        'fn_lab': 'Game data of version 1.0.0.25, as the Silver Palace Lab repository publishes it',
        'fn_sp': 'Game client text of version 1.0.0.25, as sp.csxylic.com publishes it',
        'fn_arc': 'English game text, as silverpalacearchive.com publishes it',
        'src_lab': 'AmicBeam/silver_palace_lab, {file}', 'src_sp': 'sp.csxylic.com, {name}', 'src_arc': 'silverpalacearchive.com, {name}',
    },
    'zh-TW': {
        'applies': '1.0 版本', 'rarity': '稀有度', 'stars': '{r}★', 'cls': '身分', 'passive': '被動', 'refine': '共感', 'effect': '效果',
        'm_title': '動機', 'm_desc': '《白銀之城》1.0 版本的 {n} 種動機：五星 {r5} 種、四星 {r4} 種、三星 {r3} 種。',
        'm_caveat': '效果文字是 1.0.0.25 版遊戲資料的簡體中文，以繁體字形呈現，並非繁體中文版的文字。',
        's_title': '套裝', 's_desc': '《白銀之城》1.0 版本的 {n} 種套裝效果，其中 {k} 種有部分效果須某項數值達到門檻。', 's_col': '套裝',
        's_caveat': '套裝的名稱與效果引自 1.0.0.25 版遊戲用戶端。',
        'c_title': '催化劑', 'c_desc': '《白銀之城》1.0 版本的 {n} 種催化劑：{per}。', 'c_col': '催化劑', 'el': '屬性',
        'c_caveat': '催化劑的名稱與效果引自 1.0.0.25 版遊戲用戶端。',
        'per': '{el} {k} 種', 'per_any': '{el} {k} 種', 'join': '、', 'last': '、',
        'fn_lab': '1.0.0.25 版遊戲資料，由 Silver Palace Lab 儲存庫公開',
        'fn_sp': '1.0.0.25 版遊戲用戶端文字，由 sp.csxylic.com 公開', 'fn_arc': '',
        'src_lab': 'AmicBeam/silver_palace_lab：{file}', 'src_sp': 'sp.csxylic.com：{name}', 'src_arc': '',
    },
    'zh-CN': {
        'applies': '1.0 版本', 'rarity': '稀有度', 'stars': '{r}★', 'cls': '身份', 'passive': '被动', 'refine': '共感', 'effect': '效果',
        'm_title': '动机', 'm_desc': '《白银之城》1.0 版本的 {n} 种动机：五星 {r5} 种、四星 {r4} 种、三星 {r3} 种。',
        'm_caveat': '被动在每个共感阶段的数值不同，名称则都相同。',
        's_title': '套装', 's_desc': '《白银之城》1.0 版本的 {n} 种套装效果，其中 {k} 种有部分效果须某项数值达到门槛。', 's_col': '套装',
        's_caveat': '套装的名称与效果引自 1.0.0.25 版游戏客户端。',
        'c_title': '催化剂', 'c_desc': '《白银之城》1.0 版本的 {n} 种催化剂：{per}。', 'c_col': '催化剂', 'el': '属性',
        'c_caveat': '催化剂的名称与效果引自 1.0.0.25 版游戏客户端。',
        'per': '{el} {k} 种', 'per_any': '{el} {k} 种', 'join': '、', 'last': '、',
        'fn_lab': '1.0.0.25 版游戏数据，由 Silver Palace Lab 仓库公开', 'fn_sp': '', 'fn_arc': '',
        'src_lab': 'AmicBeam/silver_palace_lab：{file}', 'src_sp': '', 'src_arc': '',
    },
    'ja': {
        'applies': 'バージョン1.0', 'rarity': 'レアリティ', 'stars': '★{r}', 'cls': 'クラス', 'passive': 'パッシブ', 'refine': '段階', 'effect': '効果',
        'm_title': 'モーティヴ', 'm_desc': '『白銀の城』バージョン1.0のモーティヴ{n}種。★5が{r5}種、★4が{r4}種、★3が{r3}種。',
        'm_caveat': '効果のテキストは1.0.0.25版ゲームデータの簡体字中国語で、日本語版のテキストではない。',
        's_title': '装備セット', 's_desc': '『白銀の城』バージョン1.0のセット効果{n}種。うち{k}種は効果の一部に能力値のしきい値がある。', 's_col': 'セット',
        's_caveat': 'セットの名前と効果はゲームクライアント1.0.0.25版のもの。',
        'c_title': '触媒', 'c_desc': '『白銀の城』バージョン1.0の触媒{n}種：{per}。', 'c_col': '触媒', 'el': '属性',
        'c_caveat': '触媒の名前と効果はゲームクライアント1.0.0.25版のもの。',
        'per': '{el}{k}種', 'per_any': '{el}{k}種', 'join': '、', 'last': '、',
        'fn_lab': 'バージョン1.0.0.25のゲームデータ（Silver Palace Lab リポジトリが公開）',
        'fn_sp': 'バージョン1.0.0.25のゲームクライアントのテキスト（sp.csxylic.com が公開）', 'fn_arc': '',
        'src_lab': 'AmicBeam/silver_palace_lab：{file}', 'src_sp': 'sp.csxylic.com：{name}', 'src_arc': '',
    },
    'ko': {
        'applies': '1.0 버전', 'rarity': '등급', 'stars': '{r}성', 'cls': '클래스', 'passive': '패시브', 'refine': '단계', 'effect': '효과',
        'm_title': '동기', 'm_desc': '〈실버 팰리스〉 1.0 버전의 동기 {n}종. 5성 {r5}종, 4성 {r4}종, 3성 {r3}종.',
        'm_caveat': '효과 텍스트는 1.0.0.25 버전 게임 데이터의 간체 중국어이며, 한국어판 텍스트가 아니다.',
        's_title': '장비 세트', 's_desc': '〈실버 팰리스〉 1.0 버전의 세트 효과 {n}종. 그중 {k}종은 효과 일부에 능력치 기준이 있다.', 's_col': '세트',
        's_caveat': '세트의 이름과 효과는 게임 클라이언트 1.0.0.25 버전의 것이다.',
        'c_title': '촉매제', 'c_desc': '〈실버 팰리스〉 1.0 버전의 촉매제 {n}종: {per}.', 'c_col': '촉매제', 'el': '속성',
        'c_caveat': '촉매제의 이름과 효과는 게임 클라이언트 1.0.0.25 버전의 것이다.',
        'per': '{el} {k}종', 'per_any': '{el} {k}종', 'join': ', ', 'last': ', ',
        'fn_lab': '1.0.0.25 버전 게임 데이터(Silver Palace Lab 저장소 공개)',
        'fn_sp': '1.0.0.25 버전 게임 클라이언트 텍스트(sp.csxylic.com 공개)', 'fn_arc': '',
        'src_lab': 'AmicBeam/silver_palace_lab: {file}', 'src_sp': 'sp.csxylic.com: {name}', 'src_arc': '',
    },
}


def yq(s):
    return json.dumps(s, ensure_ascii=False)


def frontmatter(title, desc, lang, caveat, sources):
    if len(desc) > DESC_MAX[lang]:
        sys.exit(f'{lang} {title}: the description has {len(desc)} characters, more than {DESC_MAX[lang]}')
    out = ['---', f'title: {yq(title)}', f'description: {yq(desc)}', f"appliesTo: {yq(T[lang]['applies'])}",
           f'caveat: {yq(caveat)}', f'lastVerified: {VERIFIED}', 'sources:']
    for t, u in sources:
        out += [f'  - title: {yq(t)}', f'    url: {u}']
    return '\n'.join(out + ['---', '', ''])


class Notes:
    """Footnotes, one per source, numbered in the order the page cites them; [^1] is the game data file."""

    def __init__(self, lang, lab_file, lab_url):
        self.t = T[lang]
        self.lines = [f"[^1]: {self.t['fn_lab']}: [{lab_file}]({lab_url})"]
        self.sources = [(self.t['src_lab'].format(file=lab_file), lab_url)]

    def add(self, kind, name, url):
        n = len(self.lines) + 1
        self.lines.append(f"[^{n}]: {self.t['fn_' + kind]}: [{name}]({url})")
        self.sources.append((self.t['src_' + kind].format(name=name), url))
        return f'[^{n}]'


def write(lang, slug, text):
    f = DOCS / DIRS[lang] / 'systems' / f'{slug}.md'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)


def motives(g, lang, lab):
    t = T[lang]
    notes = Notes(lang, 'release-motives.json', lab('release-motives.json'))
    by_r = {r: sorted((m for m in g['motives'] if m['rarity'] == r), key=lambda m: m['id']) for r in (5, 4, 3)}
    lines = []
    for r, ms in by_r.items():
        lines.append(f"## {t['stars'].format(r=r)}\n")
        for m in ms:
            name = m['name'][lang]
            sp = notes.add('sp', name, m['sp']) if lang != 'zh-CN' else '[^1]'
            arc = notes.add('arc', name, m['archive']) if lang == 'en' else '[^1]'
            lines.append(f"### {inline(name)}\n")
            lines.append(f"| {t['rarity']} | {t['stars'].format(r=m['rarity'])}[^1] |\n| --- | --- |")
            lines.append(f"| {t['cls']} | {g['professions'][m['profession']][lang]}{sp} |")
            lines.append(f"| {t['passive']} | 「{inline(m['passive'][lang])}」 |\n")
            lines.append(f"| {t['refine']} | {t['effect']}{arc} |\n| --- | --- |")
            for i, ref in enumerate(m['refine'], 1):
                lines.append(f"| {i} | 「{inline(ref[lang])}」 |")
            lines.append('')
    desc = t['m_desc'].format(n=len(g['motives']), r5=len(by_r[5]), r4=len(by_r[4]), r3=len(by_r[3]))
    write(lang, 'motives', frontmatter(t['m_title'], desc, lang, t['m_caveat'], notes.sources) + '\n'.join(lines) + '\n' + '\n'.join(notes.lines) + '\n')


def gear_sets(g, lang, lab):
    """One table of every set, by id. The count in the description is of the sets whose game data gives a
    stat threshold (records/gametext.json `threshold`, from release-suits.json)."""
    t = T[lang]
    notes = Notes(lang, 'release-suits.json', lab('release-suits.json'))
    lines = [f"| {t['s_col']}[^1] | {t['effect']} |", '| --- | --- |']
    for s in sorted(g['suits'], key=lambda s: int(s['id'])):
        n = notes.add('sp', s['name'][lang], s['sp']) if lang != 'zh-CN' else '[^1]'
        lines.append(f"| 「{inline(s['name'][lang])}」 | 「{inline(s['effect'][lang])}」{n} |")
    lines.append('')
    desc = t['s_desc'].format(n=len(g['suits']), k=sum(s['threshold'] for s in g['suits']))
    write(lang, 'gear-sets', frontmatter(t['s_title'], desc, lang, t['s_caveat'], notes.sources) + '\n'.join(lines) + '\n' + '\n'.join(notes.lines) + '\n')


def catalysts(g, lang, lab, elements):
    """One table per element, in the order of records/terms.json, 通用 last; each by id."""
    t = T[lang]
    notes = Notes(lang, 'release-catalysts.json', lab('release-catalysts.json'))
    lines = []
    for el in elements:
        cs = sorted((c for c in g['catalysts'] if c['element'] == el), key=lambda c: c['id'])
        if not cs:
            continue
        lines += [f"## {elements[el][lang]}\n", f"| {t['c_col']}[^1] | {t['effect']} |", '| --- | --- |']
        for c in cs:
            n = notes.add('sp', c['name'][lang], c['sp']) if lang != 'zh-CN' else '[^1]'
            lines.append(f"| 「{inline(c['name'][lang])}」 | 「{inline(c['effect'][lang])}」{n} |")
        lines.append('')
    if sum(1 for line in lines if line.startswith('| 「')) != len(g['catalysts']):
        sys.exit('catalysts: an element of the game data is missing from records/terms.json')
    per = [(t['per_any'] if el == '通用' else t['per']).format(el=elements[el][lang], k=sum(c['element'] == el for c in g['catalysts']))
           for el in elements if any(c['element'] == el for c in g['catalysts'])]
    desc = t['c_desc'].format(n=len(g['catalysts']), per=t['join'].join(per[:-1]) + t['last'] + per[-1])
    write(lang, 'catalysts', frontmatter(t['c_title'], desc, lang, t['c_caveat'], notes.sources) + '\n'.join(lines) + '\n' + '\n'.join(notes.lines) + '\n')


def main():
    g = json.loads((ROOT / 'records' / 'gametext.json').read_text())
    pins = json.loads((ROOT / 'records' / 'pins.json').read_text())['lab']
    terms = json.loads((ROOT / 'records' / 'terms.json').read_text())
    elements = {**terms['element'], **{k: v for k, v in terms['catalystElement'].items() if not k.startswith('_')}}

    def lab(file):
        return LAB.format(file=file, **pins)
    for lang in T:
        motives(g, lang, lab)
        gear_sets(g, lang, lab)
        catalysts(g, lang, lab, elements)
    print(f"{len(g['motives'])} Motives, {len(g['suits'])} gear sets, {len(g['catalysts'])} catalysts, in {len(T)} languages")


if __name__ == '__main__':
    main()
