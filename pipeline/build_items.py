"""Write the Motive, gear set, catalyst, character progression and upgrade material pages in every
language from records/gametext.json and records/progression.json.

Usage: python3 -I pipeline/build_items.py   (after pipeline/build_gametext.py and pipeline/build_progression.py)

Reads records/gametext.json, records/progression.json, records/characters.json, records/community-names.json,
records/terms.json and records/pins.json; writes src/content/docs/[<lang>/]systems/{motives,gear-sets,catalysts,
character-progression,upgrade-materials}.md. Never edit those pages by hand: change a record or a template
(T, P) and run this again. The Systems index and the other Systems pages are hand-written; src/sidebar.json
`systems` is kept by hand.

Character progression (design review, 2026-12-15): the schedules every character shares: the level-up
EXP and 盎司 (a row: from that level to the next), the ascensions with their level caps,
the skill level-up costs with each class's materials, and the talent nodes' unlock levels and costs.
Upgrade materials: each ascension, skill and talent material, its names in the five languages and the
characters that use it. Material, stat and 盎司 names are the client's strings (the SilverPalaceWiki
datasets that sp.csxylic.com is built from), in 「」;
the words of the tables are the site's own (SOURCES.md).

Game text is shown as given (AGENTS.md, Decisions): names and effects in 「」, on one line in a
table cell. Motives under their rarity, catalysts under their element (one table each: a single
long table of game text is what a readability-style extractor keeps instead of the page). Sources, one footnote each: on en, zh-TW, ja and ko the
SilverPalaceWiki dataset file of the names and effects (motives.json, with a Deep Motive's type and
highest refinement, and characters.json for the class names; equipment.json; reactor.json);
everything else, and every text on zh-CN, the pinned game data file. The progression pages cite
characters.json for the schedules and the characters of each material, items.json for the material names.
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
SP_VERSION = json.loads((ROOT / 'records' / 'pins.json').read_text())['sp']['gameVersion']
BLOB = 'https://github.com/{repo}/blob/{commit}/{path}/{file}'


def systems_record():
    """records/systems.json (pipeline/build_wikidata.py), with each part's dataset file as `url`."""
    rec = json.loads((ROOT / 'records' / 'systems.json').read_text())
    for part in ('reactor', 'implements', 'materialSources'):
        rec[part]['url'] = BLOB.format(repo=rec['repo'], commit=rec['commit'], path=rec['path'], file=rec[part]['file'])
    return rec
VERIFIED = '2026-12-25'
DESC_MAX = {'en': 110, 'zh-TW': 70, 'zh-CN': 70, 'ja': 70, 'ko': 90}  # src/lib/site.mjs LOCALES

T = {
    'en': {
        'applies': 'Version 1.0', 'rarity': 'Rarity', 'stars': '{r}★', 'cls': 'Class', 'passive': 'Passive', 'refine': 'Refinement', 'effect': 'Effect', 'type': 'Type', 'cap': 'Highest refinement',
        'm_title': 'Motives', 'm_desc': 'The {n} Motives of Silver Palace at version 1.0: {r5} 5-star, {r4} 4-star and {r3} 3-star.',
        'm_caveat': "Each refinement level gives the passive its own numbers; the passive's name is the same at every level.",
        's_title': 'Gear sets', 's_desc': 'The {n} gear set effects of Silver Palace at version 1.0; {k} of them depend partly on a stat threshold.', 's_col': 'Gear set',
        's_caveat': 'The gear set names and effects are quoted from game client version 1.0.0.41.',
        'c_title': 'Catalysts', 'c_desc': 'The {n} catalysts of Silver Palace at version 1.0: {per}.', 'c_col': 'Catalyst', 'el': 'Element',
        'c_caveat': 'The catalyst names and effects are quoted from game client version 1.0.0.41.',
        'per': '{k} {el}', 'per_any': '{k} for any element', 'join': ', ', 'last': ' and ',
        'r_h': 'Reactor', 'r_rule': 'Rule', 'r_value': 'Value', 'r_per': 'Different catalysts per character', 'r_cost': '{rp} of the first, second and third catalyst',
        'r_once': 'Copies of one catalyst in a team', 'r_trig': 'Triggered by', 'r_again': 'Triggered again', 'r_again_v': 'Its duration restarts; its buff does not stack',
        'r_get': 'Obtained from', 'r_get_v': 'The Advancement Test 「{test}」, quests and other rewards', 'r_cap_h': '{rp} cap of a team', 'r_crisis': 'Crisis Level', 'r_cap': '{rp} cap',
        'rp': 'Reactor Power', 'test': 'Mental Breakthrough',
        'i_h': 'Implement slots', 'i_slot': 'Slot', 'i_main': 'Main stat',
        'fn_lab': 'Game data of version 1.0.0.25, as the Silver Palace Lab repository publishes it',
        'fn_sp': 'Game client text of version {v}, as the SilverPalaceWiki repository publishes it',
        'fn_arc': 'English game text, as silverpalacearchive.com publishes it',
        'src_lab': 'AmicBeam/silver_palace_lab, {file}', 'src_sp': 'mc-ctrl/SilverPalaceWiki, {file}', 'src_arc': 'silverpalacearchive.com, {name}',
    },
    'zh-TW': {
        'applies': '1.0 版本', 'rarity': '稀有度', 'stars': '{r}★', 'cls': '身分', 'passive': '被動', 'refine': '共感', 'effect': '效果', 'type': '類型', 'cap': '最高共感',
        'm_title': '動機', 'm_desc': '《白銀之城》1.0 版本的 {n} 種動機：五星 {r5} 種、四星 {r4} 種、三星 {r3} 種。',
        'm_caveat': '被動在每個共感階段的數值不同，名稱則都相同。',
        's_title': '套裝', 's_desc': '《白銀之城》1.0 版本的 {n} 種套裝效果，其中 {k} 種有部分效果須某項數值達到門檻。', 's_col': '套裝',
        's_caveat': '套裝的名稱與效果引自 1.0.0.41 版遊戲用戶端。',
        'c_title': '催化劑', 'c_desc': '《白銀之城》1.0 版本的 {n} 種催化劑：{per}。', 'c_col': '催化劑', 'el': '屬性',
        'c_caveat': '催化劑的名稱與效果引自 1.0.0.41 版遊戲用戶端。',
        'per': '{el} {k} 種', 'per_any': '{el} {k} 種', 'join': '、', 'last': '、',
        'r_h': '反應釜', 'r_rule': '規則', 'r_value': '數值', 'r_per': '每位角色可配備的不同催化劑', 'r_cost': '第一、二、三個催化劑消耗的{rp}',
        'r_once': '同一種催化劑在一支隊伍內可配備', 'r_trig': '觸發時機', 'r_again': '再次觸發', 'r_again_v': '只刷新持續時間，增益不疊加',
        'r_get': '獲取方式', 'r_get_v': '進階考核任務「{test}」、任務與其他獎勵', 'r_cap_h': '隊伍的{rp}上限', 'r_crisis': '危情等級', 'r_cap': '{rp}上限',
        'rp': '反應釜功率', 'test': '心境突破',
        'i_h': '行裝部位', 'i_slot': '部位', 'i_main': '主屬性',
        'fn_lab': '1.0.0.25 版遊戲資料，由 Silver Palace Lab 儲存庫公開',
        'fn_sp': '{v} 版遊戲用戶端文字，由 SilverPalaceWiki 儲存庫公開', 'fn_arc': '',
        'src_lab': 'AmicBeam/silver_palace_lab：{file}', 'src_sp': 'mc-ctrl/SilverPalaceWiki：{file}', 'src_arc': '',
    },
    'zh-CN': {
        'applies': '1.0 版本', 'rarity': '稀有度', 'stars': '{r}★', 'cls': '身份', 'passive': '被动', 'refine': '共感', 'effect': '效果', 'type': '类型', 'cap': '最高共感',
        'm_title': '动机', 'm_desc': '《白银之城》1.0 版本的 {n} 种动机：五星 {r5} 种、四星 {r4} 种、三星 {r3} 种。',
        'm_caveat': '被动在每个共感阶段的数值不同，名称则都相同。',
        's_title': '套装', 's_desc': '《白银之城》1.0 版本的 {n} 种套装效果，其中 {k} 种有部分效果须某项数值达到门槛。', 's_col': '套装',
        's_caveat': '套装的名称与效果引自 1.0.0.25 版游戏客户端。',
        'c_title': '催化剂', 'c_desc': '《白银之城》1.0 版本的 {n} 种催化剂：{per}。', 'c_col': '催化剂', 'el': '属性',
        'c_caveat': '催化剂的名称与效果引自 1.0.0.25 版游戏客户端。',
        'per': '{el} {k} 种', 'per_any': '{el} {k} 种', 'join': '、', 'last': '、',
        'r_h': '反应釜', 'r_rule': '规则', 'r_value': '数值', 'r_per': '每位角色可装配的不同催化剂', 'r_cost': '第一、二、三个催化剂消耗的{rp}',
        'r_once': '同一种催化剂在一支队伍内可装配', 'r_trig': '触发时机', 'r_again': '再次触发', 'r_again_v': '只刷新持续时间，增益不叠加',
        'r_get': '获取方式', 'r_get_v': '进阶考核任务“{test}”、任务与其他奖励', 'r_cap_h': '队伍的{rp}上限', 'r_crisis': '危情等级', 'r_cap': '{rp}上限',
        'rp': '反应釜功率', 'test': '心境突破',
        'i_h': '行装部位', 'i_slot': '部位', 'i_main': '主属性',
        'fn_lab': '1.0.0.25 版游戏数据，由 Silver Palace Lab 仓库公开', 'fn_sp': '{v} 版游戏客户端数据与文字，由 SilverPalaceWiki 仓库公开', 'fn_arc': '',
        'src_lab': 'AmicBeam/silver_palace_lab：{file}', 'src_sp': 'mc-ctrl/SilverPalaceWiki：{file}', 'src_arc': '',
    },
    'ja': {
        'applies': 'バージョン1.0', 'rarity': 'レアリティ', 'stars': '★{r}', 'cls': 'クラス', 'passive': 'パッシブ', 'refine': '段階', 'effect': '効果', 'type': '種類', 'cap': '最高段階',
        'm_title': 'モーティヴ', 'm_desc': '『白銀の城』バージョン1.0のモーティヴ{n}種。★5が{r5}種、★4が{r4}種、★3が{r3}種。',
        'm_caveat': 'パッシブの数値は段階ごとに異なり、名前はどの段階でも同じ。',
        's_title': '装備セット', 's_desc': '『白銀の城』バージョン1.0のセット効果{n}種。うち{k}種は効果の一部に能力値のしきい値がある。', 's_col': 'セット',
        's_caveat': 'セットの名前と効果はゲームクライアント1.0.0.41版のもの。',
        'c_title': '触媒', 'c_desc': '『白銀の城』バージョン1.0の触媒{n}種：{per}。', 'c_col': '触媒', 'el': '属性',
        'c_caveat': '触媒の名前と効果はゲームクライアント1.0.0.41版のもの。',
        'per': '{el}{k}種', 'per_any': '{el}{k}種', 'join': '、', 'last': '、',
        'r_h': 'リアクター', 'r_rule': 'ルール', 'r_value': '値', 'r_per': 'キャラクター1人が装着できる異なる触媒', 'r_cost': '1つ目・2つ目・3つ目の触媒が消費する{rp}',
        'r_once': '同じ触媒をチーム内で装着できる数', 'r_trig': '発動のタイミング', 'r_again': '再発動', 'r_again_v': '持続時間が更新され、強化効果はスタックしない',
        'r_get': '入手方法', 'r_get_v': '昇格審査ミッション「{test}」、ミッションと各種報酬', 'r_cap_h': 'チームの{rp}上限', 'r_crisis': 'クライシスレベル', 'r_cap': '{rp}上限',
        'rp': 'リアクターパワー', 'test': '心境突破',
        'i_h': '装備の部位', 'i_slot': '部位', 'i_main': 'メインステータス',
        'fn_lab': 'バージョン1.0.0.25のゲームデータ（Silver Palace Lab リポジトリが公開）',
        'fn_sp': 'バージョン{v}のゲームクライアントのテキスト（SilverPalaceWiki リポジトリが公開）', 'fn_arc': '',
        'src_lab': 'AmicBeam/silver_palace_lab：{file}', 'src_sp': 'mc-ctrl/SilverPalaceWiki：{file}', 'src_arc': '',
    },
    'ko': {
        'applies': '1.0 버전', 'rarity': '등급', 'stars': '{r}성', 'cls': '클래스', 'passive': '패시브', 'refine': '단계', 'effect': '효과', 'type': '종류', 'cap': '최고 단계',
        'm_title': '동기', 'm_desc': '〈실버 팰리스〉 1.0 버전의 동기 {n}종. 5성 {r5}종, 4성 {r4}종, 3성 {r3}종.',
        'm_caveat': '패시브의 수치는 단계마다 다르며, 이름은 모든 단계에서 같다.',
        's_title': '장비 세트', 's_desc': '〈실버 팰리스〉 1.0 버전의 세트 효과 {n}종. 그중 {k}종은 효과 일부에 능력치 기준이 있다.', 's_col': '세트',
        's_caveat': '세트의 이름과 효과는 게임 클라이언트 1.0.0.41 버전의 것이다.',
        'c_title': '촉매제', 'c_desc': '〈실버 팰리스〉 1.0 버전의 촉매제 {n}종: {per}.', 'c_col': '촉매제', 'el': '속성',
        'c_caveat': '촉매제의 이름과 효과는 게임 클라이언트 1.0.0.41 버전의 것이다.',
        'per': '{el} {k}종', 'per_any': '{el} {k}종', 'join': ', ', 'last': ', ',
        'r_h': '리액터', 'r_rule': '규칙', 'r_value': '값', 'r_per': '캐릭터 한 명이 장착할 수 있는 서로 다른 촉매제', 'r_cost': '첫째·둘째·셋째 촉매제가 소모하는 {rp}',
        'r_once': '같은 촉매제를 한 파티에 장착할 수 있는 수', 'r_trig': '발동 시점', 'r_again': '다시 발동', 'r_again_v': '지속시간만 초기화되고 버프는 중첩되지 않는다',
        'r_get': '획득 방법', 'r_get_v': "진급 시험 퀘스트 '{test}', 퀘스트와 그 밖의 보상", 'r_cap_h': '파티의 {rp} 상한', 'r_crisis': '위기 등급', 'r_cap': '{rp} 상한',
        'rp': '리액터 출력', 'test': '자아 극복',
        'i_h': '장비 부위', 'i_slot': '부위', 'i_main': '주 능력치',
        'fn_lab': '1.0.0.25 버전 게임 데이터(Silver Palace Lab 저장소 공개)',
        'fn_sp': '{v} 버전 게임 클라이언트 텍스트(SilverPalaceWiki 저장소 공개)', 'fn_arc': '',
        'src_lab': 'AmicBeam/silver_palace_lab: {file}', 'src_sp': 'mc-ctrl/SilverPalaceWiki: {file}', 'src_arc': '',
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


def sp_file(url):
    """A dataset file's path in its repository, from its address at the pinned commit (WikiOutput/<file>)."""
    return url.split('/blob/', 1)[1].split('/', 1)[1]


class Notes:
    """Footnotes, one per source, numbered in the order the page cites them; [^1] is the game data file."""

    def __init__(self, lang, lab_file, lab_url):
        self.t = T[lang]
        self.lines = [f"[^1]: {self.t['fn_lab']}: [{lab_file}]({lab_url})"]
        self.sources = [(self.t['src_lab'].format(file=lab_file), lab_url)]
        self.by = {}

    def sp(self, url):
        """The note of a SilverPalaceWiki dataset file, added the first time the page cites it."""
        if url not in self.by:
            self.by[url] = f'[^{len(self.lines) + 1}]'
            self.lines.append(f"{self.by[url]}: {self.t['fn_sp'].format(v=SP_VERSION)}: [{sp_file(url)}]({url})")
            self.sources.append((self.t['src_sp'].format(file=sp_file(url)), url))
        return self.by[url]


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
            sp = notes.sp(m['sp']) if lang != 'zh-CN' else '[^1]'
            # The class names are characters.json's (`identities`); which class, motives.json's.
            cls = sp + notes.sp(g['professionsSp']) if lang != 'zh-CN' else '[^1]'
            lines.append(f"### {inline(name)}\n")
            lines.append(f"| {t['rarity']} | {t['stars'].format(r=m['rarity'])}[^1] |\n| --- | --- |")
            lines.append(f"| {t['cls']} | {g['professions'][m['profession']][lang]}{cls} |")
            if m.get('type'):
                lines.append(f"| {t['type']} | 「{inline(m['type'][lang])}」{sp} |")
                lines.append(f"| {t['cap']} | {m['refineCap']}{sp} |")
            lines.append(f"| {t['passive']} | 「{inline(m['passive'][lang])}」 |\n")
            lines.append(f"| {t['refine']} | {t['effect']}{sp} |\n| --- | --- |")
            for i, ref in enumerate(m['refine'], 1):
                lines.append(f"| {i} | 「{inline(ref[lang])}」 |")
            lines.append('')
    desc = t['m_desc'].format(n=len(g['motives']), r5=len(by_r[5]), r4=len(by_r[4]), r3=len(by_r[3]))
    write(lang, 'motives', frontmatter(t['m_title'], desc, lang, t['m_caveat'], notes.sources) + '\n'.join(lines) + '\n' + '\n'.join(notes.lines) + '\n')


def gear_sets(g, lang, lab, sysrec):
    """One table of every set, by id, then the four Implement slots with the main stat of each
    (records/systems.json). The count in the description is of the sets whose game data gives a
    stat threshold (records/gametext.json `threshold`, from release-suits.json)."""
    t = T[lang]
    notes = Notes(lang, 'release-suits.json', lab('release-suits.json'))
    lines = [f"| {t['s_col']}[^1] | {t['effect']} |", '| --- | --- |']
    for s in sorted(g['suits'], key=lambda s: int(s['id'])):
        n = notes.sp(s['sp']) if lang != 'zh-CN' else '[^1]'
        lines.append(f"| 「{inline(s['name'][lang])}」 | 「{inline(s['effect'][lang])}」{n} |")
    imp = sysrec['implements']
    n = notes.sp(imp['url'])
    lines += ['', f"## {t['i_h']}\n", f"| {t['i_slot']}{n} | {t['i_main']}{n} |", '| --- | --- |']
    for slot in imp['slots']:
        lines.append(f"| {inline(slot['name'][lang])} | {inline(slot['mainName'][lang])} |")
    lines.append('')
    desc = t['s_desc'].format(n=len(g['suits']), k=sum(s['threshold'] for s in g['suits']))
    write(lang, 'gear-sets', frontmatter(t['s_title'], desc, lang, t['s_caveat'], notes.sources) + '\n'.join(lines) + '\n' + '\n'.join(notes.lines) + '\n')


def catalysts(g, lang, lab, elements, sysrec, words):
    """The Reactor rules (records/systems.json: catalysts per character, the Reactor Power of each, the
    team's cap per Crisis Level; the one-per-team, trigger and refresh rules and the Advancement Test
    from the client's catalyst help text in reactor.json, in the site's words), then one table per
    element, in the order of records/terms.json, 通用 last; each by id."""
    t = T[lang]
    notes = Notes(lang, 'release-catalysts.json', lab('release-catalysts.json'))
    r = sysrec['reactor']
    n = notes.sp(r['url'])
    rp = t['rp']
    lines = [f"## {t['r_h']}\n", f"| {t['r_rule']} | {t['r_value']}{n} |", '| --- | --- |',
             f"| {t['r_per']} | {r['perCharacter']} |",
             f"| {t['r_cost'].format(rp=rp)} | {t['join'].join(str(c) for c in r['slotCosts'])} |",
             f"| {t['r_once']} | 1 |",
             f"| {t['r_trig']} | {words['奇袭技'][lang]} |",
             f"| {t['r_again']} | {t['r_again_v']} |",
             f"| {t['r_get']} | {t['r_get_v'].format(test=t['test'])} |",
             '', f"### {t['r_cap_h'].format(rp=rp)}\n", f"| {t['r_crisis']}{n} | {t['r_cap'].format(rp=rp)} |", '| --- | --- |']
    lines += [f"| {c['crisis']} | {c['power']} |" for c in r['powerCaps']]
    lines.append('')
    for el in elements:
        cs = sorted((c for c in g['catalysts'] if c['element'] == el), key=lambda c: c['id'])
        if not cs:
            continue
        lines += [f"## {elements[el][lang]}\n", f"| {t['c_col']}[^1] | {t['effect']} |", '| --- | --- |']
        for c in cs:
            n = notes.sp(c['sp']) if lang != 'zh-CN' else '[^1]'
            lines.append(f"| 「{inline(c['name'][lang])}」 | 「{inline(c['effect'][lang])}」{n} |")
        lines.append('')
    if sum(1 for line in lines if line.startswith('| 「')) != len(g['catalysts']):
        sys.exit('catalysts: an element of the game data is missing from records/terms.json')
    per = [(t['per_any'] if el == '通用' else t['per']).format(el=elements[el][lang], k=sum(c['element'] == el for c in g['catalysts']))
           for el in elements if any(c['element'] == el for c in g['catalysts'])]
    desc = t['c_desc'].format(n=len(g['catalysts']), per=t['join'].join(per[:-1]) + t['last'] + per[-1])
    write(lang, 'catalysts', frontmatter(t['c_title'], desc, lang, t['c_caveat'], notes.sources) + '\n'.join(lines) + '\n' + '\n'.join(notes.lines) + '\n')


# Character progression and upgrade materials: the site's words in each language.
P = {
    'en': {
        'applies': 'Version 1.0', 'total': 'Total', 'lvl': 'Level', 'oz_next': '{oz} to the next level',
        'p_title': 'Character progression',
        'p_desc': 'Silver Palace 1.0 character progression: levels 1 to 80, six ascensions, skill levels to 10, 12 talent nodes.',
        'p_caveat': 'Level-up costs count from the level a character is at: level 1 to 2 takes 1,000 EXP and 240 Ounce.',
        'levelup': 'Level-up', 'exp_next': 'EXP to the next level', 'exp_cum': 'EXP from level 1',
        'asc_h': 'Ascension', 'asc': 'Ascension', 'at': 'At level', 'crisis': 'Crisis Level needed', 'cap': 'Level cap after',
        'conc': 'Concentrate', 'second': 'Second material', 'third': 'Third material', 'grade': 'grade {n}', 'grade_h': 'Grade {n}', 'grade_col': 'Grade',
        'asc_list': ['Second material: one of four, by character.', 'Third material: one of five families of four grades, by character.'],
        'skill_h': 'Skill level-up', 'by_class': 'Materials by class', 'costs': 'Costs of each skill', 'cls': 'Class',
        'skill_lvl': 'Skill level', 'asc_need': 'Ascension needed', 'cls_mat': 'Class material', 'shared_mat': 'Shared material',
        'same': 'The four skills, {slots}, each cost the same.', 'and': ' and ', 'comma': ', ',
        'tal_h': 'Talents', 'node': 'Node', 'unlock': 'Unlock level', 'requires': 'Requires node',
        'tal_note': 'Nodes 1 to 4 are the four skills and node 5 the passive skill. The stat and value of nodes 6 to 17 depend on the character: its page.',
        'm_title': 'Upgrade materials',
        'm_desc': 'The {n} ascension, skill and talent materials of Silver Palace 1.0 and the characters that use each.',
        'm_caveat': "Ascension materials depend on the character; skill and talent materials depend on the character's class.",
        'm_asc': 'Ascension materials', 'm_conc': 'Concentrates', 'm_second': 'Second materials', 'm_third': 'Third materials',
        'm_skill': 'Skill and talent materials', 'm_items': 'Class and shared materials',
        'obtain': 'Obtained from',
        'mat': 'Material', 'el': 'Element', 'other': 'Other names', 'chars': 'Characters', 'classes': 'Classes', 'all': 'All classes',
        'fn_lab': 'Game data of version 1.0.0.25, as the Silver Palace Lab repository publishes it',
        'fn_sp': 'Game client data and text of version {v}, as the SilverPalaceWiki repository publishes it',
        'src_lab': 'AmicBeam/silver_palace_lab, {file}', 'src_sp': 'mc-ctrl/SilverPalaceWiki, {file}',
    },
    'zh-TW': {
        'applies': '1.0 版本', 'total': '合計', 'lvl': '等級', 'oz_next': '升至下一級的{oz}',
        'p_title': '角色養成',
        'p_desc': '《白銀之城》1.0 版本的角色養成：等級 1 至 80、六次突破、技能等級 1 至 10 與 12 個天賦節點。',
        'p_caveat': '升級消耗按目前等級計算：1 級升到 2 級需要 1,000 經驗值與 240 盎司。',
        'levelup': '升級', 'exp_next': '升至下一級的經驗值', 'exp_cum': '自 1 級起的累計經驗值',
        'asc_h': '突破', 'asc': '突破', 'at': '突破時等級', 'crisis': '所需危情等級', 'cap': '突破後等級上限',
        'conc': '原液', 'second': '第二種材料', 'third': '第三種材料', 'grade': '{n} 階', 'grade_h': '{n} 階', 'grade_col': '品階',
        'asc_list': ['第二種材料：共四種，依角色而定。', '第三種材料：共五個系列，各分四階，依角色而定。'],
        'skill_h': '技能升級', 'by_class': '各身分的材料', 'costs': '每個技能的消耗', 'cls': '身分',
        'skill_lvl': '技能等級', 'asc_need': '所需突破', 'cls_mat': '身分材料', 'shared_mat': '共通材料',
        'same': '四個技能（{slots}）的消耗相同。', 'and': '、', 'comma': '、',
        'tal_h': '天賦', 'node': '節點', 'unlock': '解鎖等級', 'requires': '前置節點',
        'tal_note': '節點 1 至 4 是四個技能，節點 5 是被動技能。節點 6 至 17 的項目與數值依角色而定，見各角色頁面。',
        'm_title': '養成材料',
        'm_desc': '《白銀之城》1.0 版本的 {n} 種突破、技能與天賦材料，以及使用各材料的角色。',
        'm_caveat': '突破材料依角色而定；技能與天賦材料依角色的身分而定。',
        'm_asc': '突破材料', 'm_conc': '原液', 'm_second': '第二種材料', 'm_third': '第三種材料',
        'm_skill': '技能與天賦材料', 'm_items': '身分材料與共通材料',
        'obtain': '獲取途徑',
        'mat': '材料', 'el': '屬性', 'other': '其他語言名稱', 'chars': '角色', 'classes': '身分', 'all': '所有身分',
        'fn_lab': '1.0.0.25 版遊戲資料，由 Silver Palace Lab 儲存庫公開',
        'fn_sp': '{v} 版遊戲用戶端資料與文字，由 SilverPalaceWiki 儲存庫公開',
        'src_lab': 'AmicBeam/silver_palace_lab：{file}', 'src_sp': 'mc-ctrl/SilverPalaceWiki：{file}',
    },
    'zh-CN': {
        'applies': '1.0 版本', 'total': '合计', 'lvl': '等级', 'oz_next': '升至下一级的{oz}',
        'p_title': '角色养成',
        'p_desc': '《白银之城》1.0 版本的角色养成：等级 1 至 80、六次突破、技能等级 1 至 10 与 12 个天赋节点。',
        'p_caveat': '升级消耗按当前等级计算：1 级升到 2 级需要 1,000 经验值与 240 盎司。',
        'levelup': '升级', 'exp_next': '升至下一级的经验值', 'exp_cum': '自 1 级起的累计经验值',
        'asc_h': '突破', 'asc': '突破', 'at': '突破时等级', 'crisis': '所需危情等级', 'cap': '突破后等级上限',
        'conc': '原液', 'second': '第二种材料', 'third': '第三种材料', 'grade': '{n} 阶', 'grade_h': '{n} 阶', 'grade_col': '品阶',
        'asc_list': ['第二种材料：共四种，依角色而定。', '第三种材料：共五个系列，各分四阶，依角色而定。'],
        'skill_h': '技能升级', 'by_class': '各身份的材料', 'costs': '每个技能的消耗', 'cls': '身份',
        'skill_lvl': '技能等级', 'asc_need': '所需突破', 'cls_mat': '身份材料', 'shared_mat': '通用材料',
        'same': '四个技能（{slots}）的消耗相同。', 'and': '、', 'comma': '、',
        'tal_h': '天赋', 'node': '节点', 'unlock': '解锁等级', 'requires': '前置节点',
        'tal_note': '节点 1 至 4 是四个技能，节点 5 是被动技能。节点 6 至 17 的项目与数值依角色而定，见各角色页面。',
        'm_title': '养成材料',
        'm_desc': '《白银之城》1.0 版本的 {n} 种突破、技能与天赋材料，以及使用各材料的角色。',
        'm_caveat': '突破材料依角色而定；技能与天赋材料依角色的身份而定。',
        'm_asc': '突破材料', 'm_conc': '原液', 'm_second': '第二种材料', 'm_third': '第三种材料',
        'm_skill': '技能与天赋材料', 'm_items': '身份材料与通用材料',
        'obtain': '获取途径',
        'mat': '材料', 'el': '属性', 'other': '其他语言名称', 'chars': '角色', 'classes': '身份', 'all': '所有身份',
        'fn_lab': '1.0.0.25 版游戏数据，由 Silver Palace Lab 仓库公开',
        'fn_sp': '{v} 版游戏客户端数据与文字，由 SilverPalaceWiki 仓库公开',
        'src_lab': 'AmicBeam/silver_palace_lab：{file}', 'src_sp': 'mc-ctrl/SilverPalaceWiki：{file}',
    },
    'ja': {
        'applies': 'バージョン1.0', 'total': '合計', 'lvl': 'レベル', 'oz_next': '次のレベルまでの{oz}',
        'p_title': 'キャラクター育成',
        'p_desc': '『白銀の城』バージョン1.0のキャラクター育成。レベル1〜80、突破6回、スキルレベル1〜10、天賦ノード12個。',
        'p_caveat': 'レベルアップの消費は今のレベルで数える。レベル1から2には経験値1,000とオンス240が必要。',
        'levelup': 'レベルアップ', 'exp_next': '次のレベルまでの経験値', 'exp_cum': 'レベル1からの累計経験値',
        'asc_h': '突破', 'asc': '突破', 'at': '突破時レベル', 'crisis': '必要なクライシスレベル', 'cap': '突破後のレベル上限',
        'conc': '原液', 'second': '2つ目の素材', 'third': '3つ目の素材', 'grade': '{n}段階', 'grade_h': '{n}段階', 'grade_col': '段階',
        'asc_list': ['2つ目の素材：4種のうち1種で、キャラクターごとに異なる。', '3つ目の素材：4段階ずつの5系統のうち1系統で、キャラクターごとに異なる。'],
        'skill_h': 'スキルレベルアップ', 'by_class': 'クラス別の素材', 'costs': 'スキル1つあたりの消費', 'cls': 'クラス',
        'skill_lvl': 'スキルレベル', 'asc_need': '必要な突破', 'cls_mat': 'クラス素材', 'shared_mat': '共通素材',
        'same': '4つのスキル（{slots}）の消費は同じ。', 'and': '、', 'comma': '、',
        'tal_h': '天賦', 'node': 'ノード', 'unlock': '解放レベル', 'requires': '前提ノード',
        'tal_note': 'ノード1〜4は4つのスキル、ノード5はパッシブ。ノード6〜17のステータスと数値はキャラクターごとに異なり、各キャラクターのページにある。',
        'm_title': '育成素材',
        'm_desc': '『白銀の城』バージョン1.0の突破・スキル・天賦素材{n}種と、各素材を使うキャラクター。',
        'm_caveat': '突破素材はキャラクターごとに、スキル・天賦素材はキャラクターのクラスごとに決まる。',
        'm_asc': '突破素材', 'm_conc': '原液', 'm_second': '2つ目の素材', 'm_third': '3つ目の素材',
        'm_skill': 'スキル・天賦素材', 'm_items': 'クラス素材と共通素材',
        'obtain': '入手方法',
        'mat': '素材', 'el': '属性', 'other': '他の言語での名前', 'chars': 'キャラクター', 'classes': 'クラス', 'all': '全クラス',
        'fn_lab': 'バージョン1.0.0.25のゲームデータ（Silver Palace Lab リポジトリが公開）',
        'fn_sp': 'バージョン{v}のゲームクライアントのデータとテキスト（SilverPalaceWiki リポジトリが公開）',
        'src_lab': 'AmicBeam/silver_palace_lab：{file}', 'src_sp': 'mc-ctrl/SilverPalaceWiki：{file}',
    },
    'ko': {
        'applies': '1.0 버전', 'total': '합계', 'lvl': '레벨', 'oz_next': '다음 레벨까지의 {oz}',
        'p_title': '캐릭터 육성',
        'p_desc': '〈실버 팰리스〉 1.0 버전의 캐릭터 육성. 레벨 1~80, 돌파 6회, 스킬 레벨 1~10, 특성 노드 12개.',
        'p_caveat': '레벨업 비용은 현재 레벨 기준이다. 레벨 1에서 2로 올리려면 경험치 1,000과 온스 240이 필요하다.',
        'levelup': '레벨업', 'exp_next': '다음 레벨까지의 경험치', 'exp_cum': '레벨 1부터의 누적 경험치',
        'asc_h': '돌파', 'asc': '돌파', 'at': '돌파 레벨', 'crisis': '필요 위기 등급', 'cap': '돌파 후 레벨 상한',
        'conc': '원액', 'second': '두 번째 재료', 'third': '세 번째 재료', 'grade': '{n}단계', 'grade_h': '{n}단계', 'grade_col': '단계',
        'asc_list': ['두 번째 재료: 네 종류 중 하나로, 캐릭터마다 다르다.', '세 번째 재료: 4단계씩인 다섯 계열 중 하나로, 캐릭터마다 다르다.'],
        'skill_h': '스킬 레벨업', 'by_class': '클래스별 재료', 'costs': '스킬 하나의 소모량', 'cls': '클래스',
        'skill_lvl': '스킬 레벨', 'asc_need': '필요 돌파', 'cls_mat': '클래스 재료', 'shared_mat': '공통 재료',
        'same': '네 스킬({slots})의 소모량은 같다.', 'and': ', ', 'comma': ', ',
        'tal_h': '특성', 'node': '노드', 'unlock': '해제 레벨', 'requires': '선행 노드',
        'tal_note': '노드 1~4는 네 스킬, 노드 5는 패시브 스킬이다. 노드 6~17의 능력치와 수치는 캐릭터마다 다르며, 각 캐릭터 페이지에 있다.',
        'm_title': '육성 재료',
        'm_desc': '〈실버 팰리스〉 1.0 버전의 돌파·스킬·특성 재료 {n}종과 각 재료를 쓰는 캐릭터.',
        'm_caveat': '돌파 재료는 캐릭터마다, 스킬·특성 재료는 캐릭터의 클래스마다 정해진다.',
        'm_asc': '돌파 재료', 'm_conc': '원액', 'm_second': '두 번째 재료', 'm_third': '세 번째 재료',
        'm_skill': '스킬·특성 재료', 'm_items': '클래스 재료와 공통 재료',
        'obtain': '획득 경로',
        'mat': '재료', 'el': '속성', 'other': '다른 언어 이름', 'chars': '캐릭터', 'classes': '클래스', 'all': '모든 클래스',
        'fn_lab': '1.0.0.25 버전 게임 데이터(Silver Palace Lab 저장소 공개)',
        'fn_sp': '{v} 버전 게임 클라이언트 데이터와 텍스트(SilverPalaceWiki 저장소 공개)',
        'src_lab': 'AmicBeam/silver_palace_lab: {file}', 'src_sp': 'mc-ctrl/SilverPalaceWiki: {file}',
    },
}
LANG_ORDER = ('en', 'zh-TW', 'zh-CN', 'ja', 'ko')
SHARED = '11300000'
PASSIVE = '被动技能'
SKILL_SLOTS = ('普攻', '技能', '绝技', '奇袭技')


def page_link(lang, path):
    d = DIRS[lang]
    return f'/{d}/{path}/' if d else f'/{path}/'


class SourceNotes:
    """Footnotes, one per source document, numbered in the order the page first cites them."""

    def __init__(self, lang):
        self.p = P[lang]
        self.by, self.lines, self.sources = {}, [], []

    def cite(self, url, note, source):
        if url not in self.by:
            self.by[url] = len(self.by) + 1
            self.lines.append(f"[^{self.by[url]}]: {note}: [{source[0]}]({url})")
            self.sources.append((source[1], url))
        return f'[^{self.by[url]}]'

    def lab(self, file, url):
        return self.cite(url, self.p['fn_lab'], (file, self.p['src_lab'].format(file=file)))

    def sp(self, url):
        return self.cite(url, self.p['fn_sp'].format(v=SP_VERSION), (sp_file(url), self.p['src_sp'].format(file=sp_file(url))))


def fmt(n):
    return f'{n:,}'


def char_names(lang):
    recs = json.loads((ROOT / 'records' / 'characters.json').read_text())
    return {r['slug']: r['name'][lang].strip('『』“”"\'') for r in recs}


def mat(prog, i, lang):
    return f"「{inline(prog['materials'][str(i)]['name'][lang])}」"


def progression(prog, g, lang, lab, hand):
    t = P[lang]
    notes = SourceNotes(lang)
    oz = prog['labels']['ounce'][lang]
    first = next(iter(prog['characters'].values()))
    lab_t = notes.lab('release-talents.json', lab('release-talents.json'))
    sp1 = notes.sp(first['sp'])
    out = [f"## {t['levelup']}\n",
           f"| {t['lvl']}{sp1} | {t['exp_next']} | {t['exp_cum']} | {t['oz_next'].format(oz=oz)} |", '| --- | --- | --- | --- |']
    for lv, exp, cum, o in prog['exp']:
        out.append(f"| {lv} | {fmt(exp) if lv < 80 else '—'} | {fmt(cum)} | {fmt(o) if lv < 80 else '—'} |")
    out.append(f"| {t['total']} | {fmt(prog['expTotal'])} | — | {fmt(prog['ounceTotal'])} |")
    # Ascension
    out += ['', f"## {t['asc_h']}\n",
            f"| {t['asc']}{sp1} | {t['at']} | {t['crisis']}{lab_t} | {t['cap']} | {t['conc']} | {t['second']} | {t['third']} | {oz} |",
            '| --- | --- | --- | --- | --- | --- | --- | --- |']
    tot = [0, 0, {}, 0]
    for a in prog['ascension']:
        c = a['counts']
        tot[0] += c[0]
        tot[1] += c[1]
        tot[2][a['third']] = tot[2].get(a['third'], 0) + c[2]
        tot[3] += a['ounce']
        out.append(f"| {a['tier']} | {a['level']} | {a['crisis']} | {a['capAfter']} | {c[0]} | {c[1]} | {c[2]} ({t['grade'].format(n=a['third'])}) | {fmt(a['ounce'])} |")
    third = t['comma'].join(f"{n} ({t['grade'].format(n=k)})" for k, n in sorted(tot[2].items()))
    out.append(f"| {t['total']} | — | — | — | {tot[0]} | {tot[1]} | {third} | {fmt(tot[3])} |")
    out += [''] + ['- ' + x.format(title=P[lang]['m_title'], link=page_link(lang, 'systems/upgrade-materials')) for x in t['asc_list']]
    # Skill level-up
    cls_names = g['professions']
    lab_r = notes.lab('release-roster.json', lab('release-roster.json'))
    out += ['', f"## {t['skill_h']}\n", f"### {t['by_class']}\n"]
    grades = [t['grade_h'].format(n=n) for n in range(1, 5)]
    out += [f"| {t['cls']} | {' | '.join(grades)} | {t['cls_mat']} | {t['shared_mat']} |", '| --- | --- | --- | --- | --- | --- | --- |']
    def cell(i):
        url = prog['materials'][str(i)]['sp']
        return mat(prog, i, lang) + notes.sp(url)
    for cls, x in prog['classes'].items():
        out.append(f"| {cls_names[cls][lang]}{lab_r}{lab_t} | " + ' | '.join(cell(i) for i in [*x['family'], x['item'], SHARED]) + ' |')
    cols = ['1', '2', '3', '4', 'item', 'shared']
    head = f"| {t['skill_lvl']} | {t['asc_need']} | {oz} | {' | '.join(grades)} | {t['cls_mat']} | {t['shared_mat']} |"
    out += ['', f"### {t['costs']}\n", head.replace(f"| {t['skill_lvl']} |", f"| {t['skill_lvl']}{lab_t} |", 1), '|' + ' --- |' * 9]
    sums = {k: 0 for k in cols}
    total_oz = 0
    for r in prog['skill']:
        for k in cols:
            sums[k] += r['counts'].get(k, 0)
        total_oz += r['ounce']
        out.append(f"| {r['level']} → {r['level'] + 1} | {r['ascension']} | {fmt(r['ounce'])} | " + ' | '.join(str(r['counts'].get(k, '—')) for k in cols) + ' |')
    out.append(f"| {t['total']} (1 → 10) | — | {fmt(total_oz)} | " + ' | '.join(str(sums[k] or '—') for k in cols) + ' |')
    pu = prog['passiveUnlock']
    out.append(f"| {hand['words'][PASSIVE][lang]} 0 → 1 | {pu['ascension']} | {fmt(pu['ounce'])} | " + ' | '.join(str(pu['counts'].get(k, '—')) for k in cols) + ' |')
    slots = [hand['words'][s][lang] for s in SKILL_SLOTS]
    out += ['', t['same'].format(slots=t['comma'].join(slots[:-1]) + t['and'] + slots[-1])]
    # Talents
    out += ['', f"## {t['tal_h']}\n",
            f"| {t['node']}{lab_t} | {t['unlock']} | {t['requires']} | {oz} | {' | '.join(grades)} | {t['cls_mat']} |", '|' + ' --- |' * 9]
    sums = {k: 0 for k in cols[:5]}
    total_oz = 0
    for x in prog['talentNodes']:
        for k in cols[:5]:
            sums[k] += x['counts'].get(k, 0)
        total_oz += x['ounce']
        req = t['comma'].join(str(n) for n in x['requires']) or '—'
        out.append(f"| {x['node']} | {x['level']} | {req} | {fmt(x['ounce'])} | " + ' | '.join(str(x['counts'].get(k, '—')) for k in cols[:5]) + ' |')
    out.append(f"| {t['total']} | — | — | {fmt(total_oz)} | " + ' | '.join(str(sums[k] or '—') for k in cols[:5]) + ' |')
    out += ['', t['tal_note'], '']
    desc = t['p_desc']
    write(lang, 'character-progression', frontmatter(t['p_title'], desc, lang, t['p_caveat'], notes.sources) + '\n'.join(out) + '\n' + '\n'.join(notes.lines) + '\n')


def upgrade_materials(prog, g, lang, lab, elements, sysrec):
    t = P[lang]
    names = char_names(lang)
    notes = SourceNotes(lang)
    lab_t = notes.lab('release-talents.json', lab('release-talents.json'))
    lab_r = notes.lab('release-roster.json', lab('release-roster.json'))
    lab_r = notes.lab('release-roster.json', lab('release-roster.json'))
    M = prog['materials']
    sp_char = {slug: c['sp'] for slug, c in prog['characters'].items()}

    def other(i):
        n = M[str(i)]['name']
        seen, xs = {n[lang]}, []
        for k in LANG_ORDER:
            if n[k] not in seen:
                seen.add(n[k])
                xs.append(inline(n[k]))
        return ' / '.join(xs)

    def who(slugs, cite):
        # One mark for the cell: every character's materials come from the same dataset file.
        out = [f"[{names[s]}]({page_link(lang, 'characters/' + s)})" for s in slugs]
        marks = ''.join(dict.fromkeys(notes.sp(sp_char[s]) for s in slugs)) if cite else ''
        return t['comma'].join(out) + marks

    def name_cell(i):
        url = M[str(i)]['sp']
        return mat(prog, i, lang) + notes.sp(url)
    srcs = sysrec['materialSources']

    def got(i):
        # The client's access paths (获取途径) of the material, in its order.
        return t['comma'].join(f"「{inline(x[lang])}」" for x in srcs['materials'][str(i)])
    sm = notes.sp(srcs['url'])
    ids = sorted(M, key=int)
    out = [f"## {t['m_asc']}\n", f"### {t['m_conc']}\n", f"| {t['mat']} | {t['el']}{lab_r} | {t['other']} | {t['obtain']}{sm} | {t['chars']} |", '| --- | --- | --- | --- | --- |']
    order = list(elements)
    for i in sorted((i for i in ids if M[i]['kind'] == 'concentrate'), key=lambda i: order.index(M[i]['element'])):
        out.append(f"| {name_cell(i)} | {elements[M[i]['element']][lang]} | {other(i)} | {got(i)} | {who(M[i]['characters'], True)} |")
    out += ['', f"### {t['m_second']}\n", f"| {t['mat']} | {t['other']} | {t['obtain']}{sm} | {t['chars']} |", '| --- | --- | --- | --- |']
    for i in (i for i in ids if M[i]['kind'] == 'second'):
        out.append(f"| {name_cell(i)} | {other(i)} | {got(i)} | {who(M[i]['characters'], True)} |")
    out += ['', f"### {t['m_third']}\n", f"| {t['mat']} | {t['grade_col']} | {t['other']} | {t['obtain']}{sm} | {t['chars']} |", '| --- | --- | --- | --- | --- |']
    # Third materials: by family (the grade-1 material's id order), then grade.
    fams = []
    for i in ids:
        if M[i]['kind'] == 'third' and M[i]['rank'] == 1:
            fams.append(M[i]['characters'])
    for f in fams:
        members = sorted((i for i in ids if M[i]['kind'] == 'third' and M[i]['characters'] == f), key=lambda i: M[i]['rank'])
        for i in members:
            out.append(f"| {name_cell(i)} | {M[i]['rank']} | {other(i)} | {got(i)} | {who(M[i]['characters'], True)} |")
    out += ['', f"## {t['m_skill']}\n", f"| {t['mat']} | {t['cls']}{lab_r}{lab_t} | {t['grade_col']} | {t['other']} | {t['obtain']}{sm} | {t['chars']} |", '| --- | --- | --- | --- | --- | --- |']
    for cls, x in prog['classes'].items():
        for n, i in enumerate(x['family'], 1):
            out.append(f"| {name_cell(i)} | {g['professions'][cls][lang]} | {n} | {other(i)} | {got(i)} | {who(M[str(i)]['characters'], False)} |")
    out += ['', f"### {t['m_items']}\n", f"| {t['mat']} | {t['classes']}{lab_r}{lab_t} | {t['other']} | {t['obtain']}{sm} | {t['chars']} |", '| --- | --- | --- | --- | --- |']
    for i in sorted({x['item'] for x in prog['classes'].values()}) + [int(SHARED)]:
        classes = [g['professions'][c][lang] for c, x in prog['classes'].items() if x['item'] == i]
        out.append(f"| {name_cell(i)} | {t['comma'].join(classes) if str(i) != SHARED else t['all']} | {other(i)} | {got(i)} | {who(M[str(i)]['characters'], False)} |")
    out.append('')
    desc = t['m_desc'].format(n=len(M))
    write(lang, 'upgrade-materials', frontmatter(t['m_title'], desc, lang, t['m_caveat'], notes.sources) + '\n'.join(out) + '\n' + '\n'.join(notes.lines) + '\n')


def main():
    g = json.loads((ROOT / 'records' / 'gametext.json').read_text())
    pins = json.loads((ROOT / 'records' / 'pins.json').read_text())['lab']
    terms = json.loads((ROOT / 'records' / 'terms.json').read_text())
    elements = {**terms['element'], **{k: v for k, v in terms['catalystElement'].items() if not k.startswith('_')}}

    def lab(file):
        return LAB.format(file=file, **pins)
    prog = json.loads((ROOT / 'records' / 'progression.json').read_text())
    hand = json.loads((ROOT / 'records' / 'community-names.json').read_text())
    sysrec = systems_record()
    for lang in T:
        motives(g, lang, lab)
        gear_sets(g, lang, lab, sysrec)
        catalysts(g, lang, lab, elements, sysrec, hand['words'])
        progression(prog, g, lang, lab, hand)
        upgrade_materials(prog, g, lang, lab, terms['element'], sysrec)
    print(f"{len(g['motives'])} Motives, {len(g['suits'])} gear sets, {len(g['catalysts'])} catalysts, "
          f"character progression, {len(prog['materials'])} upgrade materials, in {len(T)} languages")


if __name__ == '__main__':
    main()
