"""Write the Systems pages `challenges` and `gifts` in every language from records/challenges.json and
records/acquaintances.json.

Usage: python3 -I pipeline/build_systems.py   (after pipeline/build_wikidata.py)

Never edit those pages by hand: change a record or a template (T) and run this again. Names (tabs, groups,
stages, items, gifts) are the client's strings in each language, in 「」; the words of the tables are the
site's own (SOURCES.md). Every number on the pages rests on the pinned WikiOutput file the record names,
cited by one footnote per file.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_gametext import inline  # noqa: E402
from build_items import P  # noqa: E402  the footnote labels of the dataset files

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / 'src' / 'content' / 'docs'
DIRS = {'en': '', 'zh-TW': 'zh-tw', 'zh-CN': 'zh-cn', 'ja': 'ja', 'ko': 'ko'}
VERIFIED = '2026-12-25'
DESC_MAX = {'en': 110, 'zh-TW': 70, 'zh-CN': 70, 'ja': 70, 'ko': 90}
BLOB = 'https://github.com/{repo}/blob/{commit}/{path}/{file}'

T = {
    'en': {
        'applies': 'Version 1.0', 'join': ', ',
        'c_title': 'Challenges',
        'c_desc': 'Challenges are {n} stages in {g} groups that give Ounce, EXP books, Implements and upgrade materials.',
        'c_caveat': 'Case Review stages cost 60 Vitality and allow 3 runs a week shared by both groups; the other Challenges cost 30 with no weekly limit.',
        'tabs_h': 'Tabs', 'tab': 'Tab', 'groups': 'Groups', 'vit': 'Vitality per run', 'week': 'Runs per week',
        'nolimit': 'No limit', 'shared': '{n}, shared by the tab', 'unlock': 'Opens after 「{case}」.',
        'stage': 'Stage', 'crisis': 'Crisis Level', 'rec': 'Recommended level', 'enemy': 'Enemy level',
        'rewards': 'Reward preview', 'count': '{name} ×{n}',
        'g_title': 'Gifts',
        'g_desc': 'Gifts raise a character\'s Trust: {n} gifts, {p} with preferred characters and {x} exclusive to one character.',
        'g_caveat': 'A gift that the character prefers gives twice the Trust; Trust milestones raise the daily gift limits.',
        'limits_h': 'Limits', 'limit': 'Limit', 'value': 'Value',
        'l_char': 'Gifts a character accepts a day', 'l_all': 'Gifts a day in all, shared by every character', 'l_act': 'Trust a day from daily activities',
        'l_level': 'Highest Trust Level',
        'gifts_h': 'Gifts', 'gift': 'Gift', 'rarity': 'Rarity', 'stars': '{r}★', 'trust': 'Trust', 'ptrust': 'Trust if preferred',
        'pref': 'Preferred by', 'excl_h': 'Exclusive gifts', 'for': 'For', 'any': 'Any character',
    },
    'zh-TW': {
        'applies': '1.0 版本', 'join': '、',
        'c_title': '歷練',
        'c_desc': '歷練是共 {g} 組 {n} 關的關卡，產出盎司、經驗書、行裝與養成材料。',
        'c_caveat': '重案回顧每次消耗 60 精力，兩組合計每週 3 次；其他歷練每次消耗 30 精力，沒有每週次數限制。',
        'tabs_h': '分頁', 'tab': '分頁', 'groups': '關卡組', 'vit': '每次精力', 'week': '每週次數',
        'nolimit': '不限', 'shared': '{n} 次，同分頁共用', 'unlock': '完成「{case}」後開放。',
        'stage': '關卡', 'crisis': '危情等級', 'rec': '推薦等級', 'enemy': '敵人等級',
        'rewards': '獎勵預覽', 'count': '{name} ×{n}',
        'g_title': '禮物',
        'g_desc': '禮物可提升角色的默契：共 {n} 種，{p} 種有偏好角色，{x} 種為單一角色專屬。',
        'g_caveat': '送出角色偏好的禮物可得兩倍默契；默契達到一定階段後，每日贈禮上限會提高。',
        'limits_h': '上限', 'limit': '項目', 'value': '數值',
        'l_char': '每位角色每日可收禮物', 'l_all': '所有角色每日合計可收禮物', 'l_act': '每日從日常活動可得默契',
        'l_level': '默契等級上限',
        'gifts_h': '禮物', 'gift': '禮物', 'rarity': '稀有度', 'stars': '{r}★', 'trust': '默契', 'ptrust': '偏好角色可得默契',
        'pref': '偏好角色', 'excl_h': '專屬禮物', 'for': '角色', 'any': '任何角色',
    },
    'zh-CN': {
        'applies': '1.0 版本', 'join': '、',
        'c_title': '历练',
        'c_desc': '历练是共 {g} 组 {n} 关的关卡，产出盎司、经验书、行装与养成材料。',
        'c_caveat': '重案回顾每次消耗 60 精力，两组合计每周 3 次；其他历练每次消耗 30 精力，没有每周次数限制。',
        'tabs_h': '分页', 'tab': '分页', 'groups': '关卡组', 'vit': '每次精力', 'week': '每周次数',
        'nolimit': '不限', 'shared': '{n} 次，同分页共用', 'unlock': '完成「{case}」后开放。',
        'stage': '关卡', 'crisis': '危情等级', 'rec': '推荐等级', 'enemy': '敌人等级',
        'rewards': '奖励预览', 'count': '{name} ×{n}',
        'g_title': '礼物',
        'g_desc': '礼物可提升角色的默契：共 {n} 种，{p} 种有偏好角色，{x} 种为单一角色专属。',
        'g_caveat': '送出角色偏好的礼物可得两倍默契；默契达到一定阶段后，每日赠礼上限会提高。',
        'limits_h': '上限', 'limit': '项目', 'value': '数值',
        'l_char': '每位角色每日可收礼物', 'l_all': '所有角色每日合计可收礼物', 'l_act': '每日从日常活动可得默契',
        'l_level': '默契等级上限',
        'gifts_h': '礼物', 'gift': '礼物', 'rarity': '稀有度', 'stars': '{r}★', 'trust': '默契', 'ptrust': '偏好角色可得默契',
        'pref': '偏好角色', 'excl_h': '专属礼物', 'for': '角色', 'any': '任何角色',
    },
    'ja': {
        'applies': 'バージョン1.0', 'join': '、',
        'c_title': 'チャレンジ',
        'c_desc': 'チャレンジは{g}グループ・計{n}ステージで、オンス・経験値本・装備・育成素材が手に入る。',
        'c_caveat': 'ケースファイルは1回60スタミナで、2グループ合わせて週3回まで。ほかのチャレンジは1回30スタミナで、週の回数制限はない。',
        'tabs_h': 'タブ', 'tab': 'タブ', 'groups': 'グループ', 'vit': '1回のスタミナ', 'week': '週の回数',
        'nolimit': '制限なし', 'shared': '{n}回（タブ内で共通）', 'unlock': '{case}の完了後に開放。',
        'stage': 'ステージ', 'crisis': 'クライシスレベル', 'rec': '推奨レベル', 'enemy': '敵のレベル',
        'rewards': '報酬プレビュー', 'count': '{name}×{n}',
        'g_title': 'プレゼント',
        'g_desc': 'プレゼントはキャラクターとの絆を深める。全{n}種で、{p}種に好むキャラクターがあり、{x}種は1人専用。',
        'g_caveat': '好むキャラクターに贈ると、得られる絆が2倍になる。絆が一定段階に達すると1日のプレゼント上限が増える。',
        'limits_h': '上限', 'limit': '項目', 'value': '値',
        'l_char': 'キャラクター1人が1日に受け取れる数', 'l_all': '全キャラクター合計で1日に贈れる数', 'l_act': '日常の活動で1日に得られる絆',
        'l_level': '絆レベルの上限',
        'gifts_h': 'プレゼント', 'gift': 'プレゼント', 'rarity': 'レアリティ', 'stars': '★{r}', 'trust': '絆', 'ptrust': '好む場合の絆',
        'pref': '好むキャラクター', 'excl_h': '専用プレゼント', 'for': 'キャラクター', 'any': '全キャラクター',
    },
    'ko': {
        'applies': '1.0 버전', 'join': ', ',
        'c_title': '챌린지',
        'c_desc': '챌린지는 {g}개 그룹 {n}개의 스테이지로, 온스, 경험치 책, 장비, 육성 재료를 준다.',
        'c_caveat': '사건 회고는 1회 기력 60을 소모하며 두 그룹 합쳐 주 3회까지다. 다른 챌린지는 1회 기력 30이며 주간 횟수 제한이 없다.',
        'tabs_h': '탭', 'tab': '탭', 'groups': '그룹', 'vit': '1회 기력', 'week': '주간 횟수',
        'nolimit': '제한 없음', 'shared': '{n}회(탭 공통)', 'unlock': '「{case}」 완료 후 개방.',
        'stage': '스테이지', 'crisis': '위기 등급', 'rec': '권장 레벨', 'enemy': '적 레벨',
        'rewards': '보상 미리보기', 'count': '{name} ×{n}',
        'g_title': '선물',
        'g_desc': '선물은 캐릭터의 교감도를 올린다. 모두 {n}종이며 {p}종은 선호 캐릭터가 있고 {x}종은 한 캐릭터 전용이다.',
        'g_caveat': '캐릭터가 선호하는 선물은 교감도를 두 배로 준다. 교감도가 일정 단계에 이르면 하루 선물 한도가 늘어난다.',
        'limits_h': '한도', 'limit': '항목', 'value': '값',
        'l_char': '캐릭터 한 명이 하루에 받을 수 있는 선물', 'l_all': '모든 캐릭터 합계 하루 선물', 'l_act': '일상 활동으로 하루에 얻는 교감도',
        'l_level': '교감 레벨 상한',
        'gifts_h': '선물', 'gift': '선물', 'rarity': '등급', 'stars': '{r}성', 'trust': '교감도', 'ptrust': '선호 시 교감도',
        'pref': '선호 캐릭터', 'excl_h': '전용 선물', 'for': '캐릭터', 'any': '모든 캐릭터',
    },
}


def yq(s):
    return json.dumps(s, ensure_ascii=False)


def fmt(n):
    return f'{n:,}'


def page_link(lang, path):
    d = DIRS[lang]
    return f'/{d}/{path}/' if d else f'/{path}/'


def frontmatter(title, desc, lang, caveat, sources):
    if len(desc) > DESC_MAX[lang]:
        sys.exit(f'{lang} {title}: the description has {len(desc)} characters, more than {DESC_MAX[lang]}')
    out = ['---', f'title: {yq(title)}', f'description: {yq(desc)}', f"appliesTo: {yq(T[lang]['applies'])}",
           f'caveat: {yq(caveat)}', f'lastVerified: {VERIFIED}', 'sources:']
    for t, u in sources:
        out += [f'  - title: {yq(t)}', f'    url: {u}']
    return '\n'.join(out + ['---', '', ''])


class Notes:
    def __init__(self, lang, rec):
        self.lang, self.rec, self.by, self.lines, self.sources = lang, rec, {}, [], []

    def cite(self, file):
        if file not in self.by:
            n = len(self.lines) + 1
            url = BLOB.format(repo=self.rec['repo'], commit=self.rec['commit'], path=self.rec['path'], file=file)
            self.by[file] = f'[^{n}]'
            label = f"{self.rec['path']}/{file}"
            self.lines.append(f"[^{n}]: {P[self.lang]['fn_sp'].format(v=self.rec['gameVersion'])}: [{label}]({url})")
            self.sources.append((P[self.lang]['src_sp'].format(file=label), url))
        return self.by[file]


def q(s):
    return f'「{inline(s)}」'


def challenges(rec, lang):
    t = T[lang]
    notes = Notes(lang, rec)
    d = notes.cite(rec['file'])
    i = notes.cite('items.json')
    names = rec['items']
    groups = sum(len(tab['groups']) for tab in rec['tabs'])
    out = [f"## {t['tabs_h']}\n", f"| {t['tab']} | {t['groups']} | {t['vit']}{d} | {t['week']} |", '| --- | --- | --- | --- |']
    for tab in rec['tabs']:
        st = [s for g in tab['groups'] for s in g['stages']]
        vit = sorted({s['vitality'] for s in st})
        weeks = {json.dumps(s['weekly'], sort_keys=True) for s in st}
        if len(vit) != 1 or len(weeks) != 1:
            sys.exit(f"tab {tab['id']}: stages differ in Vitality or weekly limit")
        w = st[0]['weekly']
        week = t['nolimit'] if not w else (t['shared'].format(n=w['count']) if w['shared'] else str(w['count']))
        out.append(f"| {q(tab['name'][lang])} | {t['join'].join(q(g['name'][lang]) for g in tab['groups'])} | {vit[0]} | {week} |")
    for tab in rec['tabs']:
        out += ['', f"## {inline(tab['name'][lang])}"]
        for g in tab['groups']:
            out += ['', f"### {inline(g['name'][lang])}", '']
            if g['unlock']:
                out += [t['unlock'].format(case=inline(g['unlock']['case'][lang])), '']
            out += [f"| {t['stage']}{i} | {t['crisis']}{d} | {t['rec']} | {t['enemy']} | {t['rewards']}{i} |", '| --- | --- | --- | --- | --- |']
            for s in g['stages']:
                rw = t['join'].join(t['count'].format(name=q(names[r['item']][lang]), n=fmt(r['count'])) if 'count' in r
                                    else q(names[r['item']][lang]) for r in s['rewards'])
                out.append(f"| {q(s['name'][lang])} | {s['crisis']} | {s['recommendedLevel']} | {s['enemyLevel']} | {rw} |")
    desc = t['c_desc'].format(n=rec['stageCount'], g=groups)
    body = '\n'.join(out) + '\n\n' + '\n'.join(notes.lines) + '\n'
    return frontmatter(t['c_title'], desc, lang, t['c_caveat'], notes.sources) + body


def gifts(rec, lang, chars):
    t = T[lang]
    notes = Notes(lang, rec)
    c = notes.cite(rec['file'])
    i = notes.cite('items.json')
    def who(slugs):
        return t['join'].join(f"[{chars[s]['name'][lang].strip('『』“”\"\'')}]({page_link(lang, 'characters/' + s)})" for s in slugs)
    lim = rec['limits']
    out = [f"## {t['limits_h']}\n", f"| {t['limit']} | {t['value']}{c} |", '| --- | --- |',
           f"| {t['l_char']} | {lim['perCharacter']} |", f"| {t['l_all']} | {lim['all']} |",
           f"| {t['l_act']} | {lim['activityTrust']} |", f"| {t['l_level']} | {lim['maxLevel']} |"]
    regular = [g for g in rec['gifts'] if g['kind'] != 'exclusive']
    other = [g for g in rec['gifts'] if g['kind'] == 'exclusive']
    out += ['', f"## {t['gifts_h']}\n", f"| {t['gift']}{i} | {t['rarity']}{c} | {t['trust']} | {t['ptrust']} | {t['pref']} |", '| --- | --- | --- | --- | --- |']
    for g in regular:
        if g['kind'] == 'universal':
            out.append(f"| {q(g['name'][lang])} | {t['stars'].format(r=g['rarity'])} | {fmt(g['trust'])} | {fmt(g['trust'])} | {t['any']} |")
            continue
        out.append(f"| {q(g['name'][lang])} | {t['stars'].format(r=g['rarity'])} | {fmt(g['trust'])} | {fmt(g['preferredTrust'])} | {who(g['preferred'])} |")
    out += ['', f"## {t['excl_h']}\n", f"| {t['gift']}{i} | {t['rarity']}{c} | {t['trust']} | {t['for']} |", '| --- | --- | --- | --- |']
    for g in other:
        out.append(f"| {q(g['name'][lang])} | {t['stars'].format(r=g['rarity'])} | {fmt(g['trust'])} | {who(g['only'])} |")
    desc = t['g_desc'].format(n=len(rec['gifts']), p=sum(1 for g in regular if g['preferred']), x=len(other))
    body = '\n'.join(out) + '\n\n' + '\n'.join(notes.lines) + '\n'
    return frontmatter(t['g_title'], desc, lang, t['g_caveat'], notes.sources) + body


def write(lang, slug, text):
    f = DOCS / DIRS[lang] / 'systems' / f'{slug}.md'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)


def main():
    ch = json.loads((ROOT / 'records' / 'challenges.json').read_text())
    ac = json.loads((ROOT / 'records' / 'acquaintances.json').read_text())
    chars = {r['slug']: r for r in json.loads((ROOT / 'records' / 'characters.json').read_text())}
    for lang in DIRS:
        write(lang, 'challenges', challenges(ch, lang))
        write(lang, 'gifts', gifts(ac, lang, chars))
    print('wrote systems/challenges and systems/gifts in', len(DIRS), 'languages')


if __name__ == '__main__':
    main()
