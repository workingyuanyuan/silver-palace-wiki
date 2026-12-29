"""Write the Systems pages `challenges`, `enemies` and `gifts` in every language from records/challenges.json, records/enemies.json and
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


def frontmatter(title, desc, lang, caveat, sources, verified=VERIFIED, version="1.0"):
    scope = T[lang]["applies"].replace("1.0", version)
    if len(desc) > DESC_MAX[lang]:
        sys.exit(f'{lang} {title}: the description has {len(desc)} characters, more than {DESC_MAX[lang]}')
    out = ['---', f'title: {yq(title)}', f'description: {yq(desc)}', f"appliesTo: {yq(scope)}",
           f'caveat: {yq(caveat)}', f'lastVerified: {verified}', 'sources:']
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


E = {
    'en': ('Base stats', 'Level multipliers', 'Level',
           'In Silver Palace, {n} enemy templates share one set of HP, ATK and DEF multipliers for levels 1–120.',
           'A dash marks missing data. Base stats precede level scaling. Even at level 1, DEF is 1.05 times its base value.',
           'Multiply each base stat by its level multiplier. In [Challenges]({url}), apply the stage multiplier before dropping the fractional part.',
           'Stage stats include level growth and stage multipliers. [Base stats]({url}) exclude both.',),
    'zh-TW': ('基礎數值', '等級倍率', '等級',
              '《白銀之城》的 {n} 個敵人原型共用 1 至 120 級的生命值、攻擊力與防禦力成長倍率。',
              '「—」代表缺值。基礎數值不含等級倍率，1 級的防禦力就已是基礎值的 1.05 倍。',
              '各項基礎值乘以對應的等級倍率。[歷練]({url})中的敵人還要再乘以關卡倍率，最後才捨去小數。',
              '關卡數值已計入等級與關卡倍率，可能與敵人的[基礎數值]({url})不同。',),
    'zh-CN': ('基础数值', '等级倍率', '等级',
              '《白银之城》的 {n} 个敌人原型共用 1 至 120 级的生命值、攻击力与防御力成长倍率。',
              '“—”代表缺失值。基础数值不含等级倍率，1 级的防御力就已是基础值的 1.05 倍。',
              '各项基础值乘以对应的等级倍率。[历练]({url})中的敌人还要再乘以关卡倍率，最后才舍去小数。',
              '关卡数值已计入等级与关卡倍率，可能与敌人的[基础数值]({url})不同。',),
    'ja': ('基礎値', 'レベル別の倍率', 'レベル',
           '『白銀の城』では敵{n}種にレベル1～120のHP・攻撃力・防御力の共通の成長倍率が適用される。',
           '「—」は欠損値を示す。基礎値にはレベル補正が含まれず、レベル1でも防御力は基礎値の1.05倍になる。',
           '各基礎値にレベル別の倍率を掛ける。[チャレンジ]({url})ではさらにステージ倍率を掛けてから小数点以下を切り捨てる。',
           'ステージごとの数値にはレベルとステージの倍率が反映されるため、敵の[基礎値]({url})とは異なる場合がある。',),
    'ko': ('기본 능력치', '레벨별 배율', '레벨',
           '《실버 팰리스》의 적 {n}종은 1~120레벨에서 HP, 공격력, 방어력에 같은 성장 배율표를 사용한다.',
           '‘—’는 값이 없는 항목이다. 기본 능력치에는 레벨 배율이 적용되지 않아 1레벨에서도 방어력은 기본값의 1.05배다.',
           '각 기본값에 레벨별 배율을 곱한다. [챌린지]({url})에서는 스테이지 배율까지 곱한 뒤 소수점 이하를 버린다.',
           '스테이지별 수치에는 레벨과 스테이지 배율이 적용되어 적의 [기본 능력치]({url})와 다를 수 있다.',),
}


def stat_cells(values):
    return ' | '.join(fmt(n) if n is not None else '—' for n in values)


def enemies(rec, lang, headers):
    base, growth, level, desc, caveat, rule, _ = E[lang]
    title = rec['title'][lang]
    desc = desc.format(n=sum(None not in row['base'] for row in rec['roster']))
    notes = Notes(lang, rec)
    mark = notes.cite(rec['file'])
    stage = notes.cite('dungeons_wiki_data.json')
    out = [f'## {base}', '', rule.format(url=page_link(lang, 'systems/challenges')) + mark + stage, '',
           f'| {title}{mark} | ID | {headers} |', '| --- | --- | --- | --- | --- |']
    for row in rec['roster']:
        out.append(f"| {inline(row['name'][lang])} | {row['id']} | {stat_cells(row['base'])} |")
    out += ['', f'## {growth}', '', f'| {level}{mark} | {headers} |', '| --- | --- | --- | --- |']
    for lv, values in rec['growth'].items():
        out.append(f"| {lv} | " + ' | '.join(f'×{bp / 10000:.4f}' for bp in values) + ' |')
    return frontmatter(title, desc, lang, caveat, notes.sources, '2026-12-26', rec['gameVersion']) + '\n'.join(out + ['', *notes.lines, ''])


def challenges(rec, lang, enemy, headers):
    t = T[lang]
    notes = Notes(lang, rec)
    d = notes.cite(rec['file'])
    i = notes.cite('items.json')
    e = notes.cite(enemy['file'])
    level, stage_rule = E[lang][2], E[lang][-1]
    roster = {r['id']: r['name'][lang] for r in enemy['roster']}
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
    out += ['', stage_rule.format(url=page_link(lang, 'systems/enemies')) + d + e]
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
            factors = enemy['scales'][str(g['id'])]
            changes = [f'{label} ×{bp / 10000:g}' for label, bp in zip(headers.split(' | '), factors)
                       if bp not in (None, 0, 10000)]
            if changes:
                label = {'en': 'Stage multiplier', 'zh-TW': '關卡倍率', 'zh-CN': '关卡倍率',
                         'ja': 'ステージ倍率', 'ko': '스테이지 배율'}[lang]
                out += ['', f"{label} · {t['join'].join(changes)}{d}"]
            out += ['', f"| {t['stage']} | {enemy['title'][lang]}{e} | ID | {level}{d} | {headers} |",
                    '| --- | --- | --- | --- | --- | --- | --- |']
            for s in g['stages']:
                for r in enemy['stages'][str(s['id'])]:
                    lv = r['level'] if r['level'] is not None else '—'
                    out.append(f"| {q(s['name'][lang])} | {inline(roster[r['id']])} | {r['id']} | {lv} | {stat_cells(r['stats'])} |")
    desc = t['c_desc'].format(n=rec['stageCount'], g=groups)
    body = '\n'.join(out) + '\n\n' + '\n'.join(notes.lines) + '\n'
    return frontmatter(t['c_title'], desc, lang, t['c_caveat'], notes.sources, '2026-12-26', rec['gameVersion']) + body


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
    enemy = json.loads((ROOT / 'records/enemies.json').read_text())
    labels = json.loads((ROOT / 'records/progression.json').read_text())['labels']
    for lang in DIRS:
        headers = ' | '.join(labels[k][lang] for k in ('hp', 'atk', 'def'))
        write(lang, 'enemies', enemies(enemy, lang, headers))
        write(lang, 'challenges', challenges(ch, lang, enemy, headers))
        write(lang, 'gifts', gifts(ac, lang, chars))
    print('wrote systems/enemies, systems/challenges and systems/gifts in', len(DIRS), 'languages')


if __name__ == '__main__':
    main()
