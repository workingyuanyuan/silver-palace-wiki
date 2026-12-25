"""Write records/progression.json: character stats, level-up, ascension, skill and talent costs, materials.

Usage: python3 -I pipeline/build_progression.py   (after pipeline/fetch_official.py, pipeline/fetch_gametext.py
and pipeline/build_gametext.py; without the opencc module it runs itself again under uv, as
build_gametext.py does)

Reads cache/lab/release-roster.json and release-talents.json (the pinned game data, records/pins.json `lab`),
cache/gametext/sp/<commit>/characters.json and items.json (the SilverPalaceWiki datasets that
sp.csxylic.com is built from, records/pins.json `sp`: global client data 1.0.0.41), records/characters.json
and records/gametext.json (each character's lab ids). What each page shows, and from which source (owner
and design review, 2026-12-15):
  - Base stats: HP, ATK and DEF at levels 1, 20, 30, ... 80, before and after each ascension, as sp
    shows them: the character's `stats` base times the shared `level_growth_table` scale of its tier
    (the higher one at 20, 30, ... 70: the value after the ascension), divided by 10,000 and rounded
    half up (`shown`). The value before an ascension is computed: the lab's `rawBase`
    (release-roster.json) times `characterGrowth[level][tier]` (release-talents.json), rounded half up.
    The six stats that do not change with level as sp shows them (percent: base / 100, two decimals).
  - Level-up EXP and 盎司 (`level_up_costs` of the character's rarity, the same for every character):
    the row of level N is the EXP and 盎司 to go from N to N+1; the cumulative EXP is what reaching N
    takes from level 1.
  - Ascension (`breakthrough_steps`): at levels 20 ... 70, three materials and 盎司 (`money`) and the
    Crisis Level needed (`need_world_level`); the level cap before and after each ascension from the
    tiers of `level_growth_table`.
  - Skill level-up and the passive skill's unlock (lab `costs`): per level, the ascension needed,
    盎司 and the materials; checked against the dataset's skill nodes (`talent_nodes` 1-5).
  - Talents (lab `attributes` and `nodes`): 12 stat nodes per character, with the stat, value, unlock
    level, prerequisite and cost; checked against the dataset's attribute nodes.
  - Names of materials (items.json), stats (characters.json `attributes` and each talent node's
    attribute) and 盎司 (items.json item 1): the client's string in each language; a name with no
    string: the Simplified name, on zh-TW its OpenCC s2tw conversion (AGENTS.md, Decisions).

Checks; the script reports every failure and exits 1 (nothing written) on any of them:
  - The dataset's HP, ATK and DEF at every level of every character equal rawBase x growth (the
    dataset's tier, the higher one at a boundary), rounded half up.
  - The dataset's six constant stats equal the lab's baseCombatStats.
  - The level-up table and the ascension counts and 盎司 are the same for every character; the
    tiers agree with the ascension levels; each element has one concentrate.
  - The skill costs (counts, 盎司, ascension) are the same for every slot and character in the lab;
    each class has one material family and one class item; the lab's costs equal the dataset's.
  - The talent nodes: the lab's stat, unlock level, prerequisites and cost equal the dataset's;
    their costs and unlock levels are the same for every character.
  - The Detective's two forms (lab 1001, 1002) have the same stats, ascension, costs and talents
    (the pages show one table; a difference stops the script).
  - A stat's name is the same in the stat table and on every talent node; the lab's Simplified
    material names equal the dataset's.
Reported without failing (the page says where the sources disagree):
  - `DIFFERS`: a talent value that the dataset gives otherwise than the lab (the dataset's value,
    shown as sp shows it, is kept in `sp` beside the lab's value).
  - `FALLBACK`: a name with no string in a language.
"""
import json
import pathlib
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_gametext  # noqa: E402
from build_gametext import texts, s2tw, sp_load, sp_url, LANGS, SP_KEY, PIN  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAB = ROOT / 'cache' / 'lab'
OUT = ROOT / 'records' / 'progression.json'
OUNCE = 1  # the item id of 盎司
# The stat rows of sp's stat table, in its order (the character's `stats`), with the Simplified label and
# the dataset's attribute key of each; the last six are constant, keyed as the lab's baseCombatStats.
STATS = (('hp', '生命值', 'MAXHP'), ('atk', '攻击力', 'ATK'), ('def', '防御力', 'DEF'), ('critRate', '暴击率', 'ATK_CriticalChance'),
         ('critDmg', '暴击伤害', 'ATK_CriticalDamage'), ('ampRate', '谐振暴击', 'ATK_Abn_CriticalChance'),
         ('ampMult', '谐振暴击倍率', 'ATK_Abn_CriticalDamage'), ('ultChargeEff', '提升绝技准备效率', 'Liquid_AbsorbRate'),
         ('breakBoost', '击破增势', 'ATK_Pursue_BreakDEF'))
CONSTANT = [k for k, _, _ in STATS[3:]]
# The Crisis Level (危情等级) each ascension needs: the dataset's `need_world_level` against the lab's
# characterBreaks, whose BreakLevel is the tier before the ascension (owner's decision through
# advisors, 2026-12-25).

fails, notes = [], []


def rnd(x):
    return int(x.quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def num(s):
    return int(s.replace(',', ''))


def shown(v, fmt, i):
    """One of sp's numeric row values as its table displays it (flat: the first three rounded half up with
    a thousands comma; percent: hundredths, two decimals)."""
    d = Decimal(str(v))
    if fmt == 'percent':
        return f'{d / 100:.2f}%'
    return f'{rnd(d):,}' if i < 3 else flat(v)


def pct(v):
    """A lab fraction as sp shows a percent stat: two decimals."""
    return f'{Decimal(str(v)) * 100:.2f}%'


def flat(v):
    return str(int(v)) if float(v).is_integer() else str(v)


def full(names, where):
    """Every language filled: a missing string is the Simplified name (zh-TW: s2tw)."""
    out = dict(names)
    for lang in SP_KEY:
        if not out.get(lang):
            out[lang] = s2tw(out['zh-CN']) if lang == 'zh-TW' else out['zh-CN']
            notes.append(f'FALLBACK {where} {lang}: {out[lang]}')
    return {k: out[k] for k in LANGS}


class Names:
    """Names read from the datasets, each kept with the file it was read from; a name read again (a stat
    in the stat table and on a talent node) must agree."""

    def __init__(self):
        self.by = {}

    def add(self, key, d, url, where):
        n = texts(d, f'{where} {key}')
        if key in self.by:
            if self.by[key]['raw'] != n:
                fails.append(f'NAME    {key}: {where} gives {n}, {self.by[key]["where"]} gives {self.by[key]["raw"]}')
            return
        self.by[key] = {'raw': n, 'sp': url, 'where': where}

    def get(self, key):
        x = self.by[key]
        return {'name': full(x['raw'], f'{x["where"]} {key}'), 'sp': x['sp']}


def item_names(items, i, where):
    x = items.get(i)
    if x is None:
        fails.append(f'MISSING item {i} ({where}): not in items.json')
        return {'zh': str(i)}
    return x['names']


def char_data(rid, c, roster, growth, tiers, scale, levelup, attrs, items, names):
    """Stats, constants, level-up table and ascension rows of one characters.json record."""
    where = f'character {rid}'
    url = sp_url('characters.json')
    keys = [s['attribute'] for s in c['stats']]
    if keys != [k for _, _, k in STATS] or [attrs[k]['names']['zh'] for k in keys] != [zh for _, zh, _ in STATS]:
        fails.append(f'MISMATCH {where}: stat rows {keys}')
        return None
    if [s['scales_with_level'] for s in c['stats']] != [True] * 3 + [False] * 6:
        fails.append(f'MISMATCH {where}: scales_with_level {[s["scales_with_level"] for s in c["stats"]]}')
        return None
    for key, _, k in STATS:
        names.add(f'stat:{key}', attrs[k]['names'], url, where)
    names.add(f'item:{OUNCE}', item_names(items, OUNCE, where), sp_url('items.json'), where)
    raw = roster['rawBase']
    rows = {}
    for lv in range(1, c['max_level'] + 1):
        tier = max(t['tier'] for t in tiers if t['minLevel'] <= lv <= t['maxLevel'])
        # sp's numeric row: base x scale / 10,000 for HP, ATK and DEF, the base for the others.
        vals = [Decimal(s['base']) * Decimal(scale[(tier, lv)][n]) / Decimal(10000) if n < 3 else Decimal(s['base']) for n, s in enumerate(c['stats'])]
        values = [shown(v, s['format'], n) for n, (v, s) in enumerate(zip(vals, c['stats']))]
        g = growth[str(lv)][str(tier)]
        calc = [rnd(Decimal(str(raw[k])) * Decimal(str(g[n]))) for n, k in enumerate(('hp', 'atk', 'def'))]
        got = [num(v) for v in values[:3]]
        if calc != got:
            fails.append(f'MISMATCH {where} level {lv} tier {tier}: dataset {got}, rawBase x growth {calc}')
        rows[lv] = (tier, got, values[3:])
    if sorted(rows) != list(range(1, 81)):
        fails.append(f'MISSING {where}: levels {sorted(rows)[:3]}...')
    base = roster['baseCombatStats']
    want = [pct(base[k]) if k != 'breakBoost' else flat(base[k]) for k in CONSTANT]
    for lv, (_, _, const) in rows.items():
        if const != want:
            fails.append(f'MISMATCH {where} level {lv}: constant stats dataset {const}, lab {want}')
            break
    stats = []
    for t in tiers:
        lo, hi = t['minLevel'], t['maxLevel']
        if t['tier'] == 0:
            stats.append([1, 0, *rows[1][1], False])
        else:
            stats.append([lo, t['tier'], *rows[lo][1], False])
        if hi == 80:
            stats.append([80, t['tier'], *rows[80][1], False])
        else:
            g = growth[str(hi)][str(t['tier'])]
            stats.append([hi, t['tier'], *[rnd(Decimal(str(raw[k])) * Decimal(str(g[n]))) for n, k in enumerate(('hp', 'atk', 'def'))], True])
    # Level-up EXP and 盎司: [level, EXP to the next level, cumulative EXP from level 1, 盎司 to the next level]
    exp, cum = [], 0
    for r in sorted(levelup[str(c['rarity'])], key=lambda r: r['Level']):
        exp.append([r['Level'], r['MaxExp'], cum, r['Money']])
        cum += r['MaxExp']
    totals = [sum(r[1] for r in exp), sum(r[3] for r in exp)]
    # Ascension: the steps in order, each at the level cap of the tier before it.
    asc, crisis = [], []
    steps = sorted(c['breakthrough_steps'], key=lambda s: s['from_break'])
    if [(s['from_break'], s['to_break']) for s in steps] != [(n, n + 1) for n in range(len(steps))] or len(steps) != c['max_break_level']:
        fails.append(f'MISMATCH {where}: breakthrough steps {[(s["from_break"], s["to_break"]) for s in steps]}')
    for s in steps:
        if s['at_level'] != tiers[s['from_break']]['maxLevel']:
            fails.append(f'MISMATCH {where}: the ascension from tier {s["from_break"]} is at level {s["at_level"]}, the tier ends at {tiers[s["from_break"]]["maxLevel"]}')
        its = [(x['id'], x['count']) for x in s['items']]
        for i, _ in its:
            names.add(f'item:{i}', item_names(items, i, where), sp_url('items.json'), where)
        asc.append([s['at_level'], its + [(OUNCE, s['money'])]])
        crisis.append(s.get('need_world_level'))
    return {'tiers': tiers, 'stats': stats, 'constants': {k: v for k, v in zip(CONSTANT, want)}, 'exp': exp, 'expTotals': totals, 'ascension': asc, 'crisis': crisis}


def talents_data(rid, c, items, names):
    """The talent nodes (stat names, shown value, unlock level, prerequisites, items) and the skill
    nodes' cost rows (node, level, ascension needed, items) of one characters.json record."""
    nodes, costs = {}, []
    for n in c['talent_nodes']:
        cost = n.get('costs') or {}
        if n['node_kind'] == 'attribute':
            a = n['attribute']
            its = [(x['id'], x['count']) for x in cost.get('items', [])]
            for i, _ in its:
                names.add(f'item:{i}', item_names(items, i, f'talents {rid}'), sp_url('items.json'), f'talents {rid}')
            value = f'{Decimal(a["value"]) / 100:.2f}%' if a['format'] == 'percent' else flat(a['value'])
            nodes[n['node_id']] = {'label': a['names'], 'shown': value, 'level': n['unlock_level'], 'pre': n['parent_ids'],
                                   'items': [(OUNCE, cost.get('money', 0))] + its}
        elif n['node_kind'] == 'skill':
            for lv in n['levels']:
                its = [(x['id'], x['count']) for x in lv['costs']['items']]
                for i, _ in its:
                    names.add(f'item:{i}', item_names(items, i, f'talents {rid}'), sp_url('items.json'), f'talents {rid}')
                # The passive skill's unlock needs no ascension: the dataset gives null, the lab 0.
                costs.append([n['node_id'], lv['level'], lv['break_level'] or 0, [(OUNCE, lv['costs']['money'])] + its])
        else:
            fails.append(f'MISMATCH talents {rid}: node {n["node_id"]} of kind {n["node_kind"]}')
    return nodes, costs


def main():
    pins = json.loads((ROOT / 'records' / 'pins.json').read_text())['lab']
    roster = {r['id']: r for r in json.loads((LAB / 'release-roster.json').read_text())}
    tal = json.loads((LAB / 'release-talents.json').read_text())
    recs = json.loads((ROOT / 'records' / 'characters.json').read_text())
    gametext = json.loads((ROOT / 'records' / 'gametext.json').read_text())
    growth = tal['characterGrowth']
    lab_nodes = {n[0]: {'level': n[1], 'pre': n[2]} for n in tal['nodes']}
    names = Names()
    chars = sp_load('characters.json')
    by_char = {str(c['id']): c for c in chars['characters']}
    stat_attrs = {a['key']: a for a in chars['attributes']}
    item_table = {x['id']: x for x in sp_load('items.json')['items']}
    # The tiers (ascension levels 0-6) and their level ranges, from the shared growth table.
    scale = {(r['break_level'], r['level']): (r['scale_maxhp'], r['scale_atk'], r['scale_def']) for r in chars['level_growth_table']}
    tiers = [{'tier': b, 'minLevel': min(lv for t, lv in scale if t == b), 'maxLevel': max(lv for t, lv in scale if t == b)}
             for b in sorted({t for t, _ in scale})]
    if [t['tier'] for t in tiers] != list(range(len(tiers))) or any(tiers[n]['maxLevel'] != tiers[n + 1]['minLevel'] for n in range(len(tiers) - 1)):
        fails.append(f'MISMATCH level_growth_table tiers {tiers}')
    url = sp_url('characters.json')
    out = {
        '_about': 'Written by pipeline/build_progression.py; do not edit. Character progression of game data 1.0.0.25: base stats, '
                  'level-up EXP and 盎司, ascension, skill and talent costs (the SilverPalaceWiki datasets that sp.csxylic.com is '
                  'built from, global client data, records/pins.json sp, `spData`, and the pinned Silver Palace Lab data, '
                  'cross-checked), and the names of materials and stats in each page language (the client\'s strings). Rows: stats '
                  '[level, ascension tier, HP, ATK, DEF, computed]; exp [level, EXP to the next level, cumulative EXP from level 1, '
                  '盎司 to the next level]. `sp`, `spTalents`: the dataset file a fact or name was read from.',
        'gameVersion': pins['gameVersion'], 'commit': pins['commit'], 'read': '2026-12-15',
        'spData': {'repo': PIN['repo'], 'commit': PIN['commit'], 'gameVersion': PIN['gameVersion']},
        'labels': {}, 'talentStats': {}, 'materials': {}, 'exp': None, 'expTotal': None, 'ounceTotal': None,
        'ascension': None, 'skill': None, 'passiveUnlock': None, 'talentNodes': None, 'classes': {}, 'characters': {},
    }
    per = {}
    exp_seen, asc_seen, tal_cost_seen, skill_seen = set(), set(), set(), set()
    concentrate = {}
    for rec in recs:
        ids = gametext['characters'][rec['slug']]['ids']
        forms = []
        for rid in ids:
            lab = roster[rid]
            if rid not in by_char:
                fails.append(f'MISSING character {rid}: not in characters.json')
                continue
            cr = by_char[rid]
            c = char_data(rid, cr, lab, growth, tiers, scale, chars['level_up_costs'], stat_attrs, item_table, names)
            if c is None:
                continue
            where = f'character {rid} {lab["name"]}'
            exp_seen.add(json.dumps([c['exp'], c['expTotals']]))
            # Ascension: counts and 盎司 shared; three materials per character.
            shape = [[lv, [n for _, n in items]] for lv, items in c['ascension']]
            asc_seen.add(json.dumps(shape))
            mats = [[a for a, _ in items if a != OUNCE] for _, items in c['ascension']]
            if any(len(m) != 3 for m in mats) or len({m[0] for m in mats}) != 1 or len({m[1] for m in mats}) != 1:
                fails.append(f'MISMATCH {where}: ascension materials {mats}')
                continue
            third = []
            for m in mats:
                if m[2] not in third:
                    third.append(m[2])
            if concentrate.setdefault(lab['element'], mats[0][0]) != mats[0][0]:
                fails.append(f'MISMATCH {where}: element {lab["element"]} concentrate {mats[0][0]}, another character {concentrate[lab["element"]]}')
            # Skill costs (lab) against the dataset's skill nodes.
            nodes, sp_costs = talents_data(rid, cr, item_table, names)
            lab_costs = tal['costs'][rid]
            want = [[r[0], r[1], r[2], [(OUNCE, r[3])] + [tuple(x) for x in r[4]]] for r in lab_costs]
            if json.dumps(want) != json.dumps([[a, b, c_, [tuple(x) for x in d]] for a, b, c_, d in sp_costs]):
                fails.append(f'MISMATCH {where}: skill costs of release-talents.json and characters.json differ')
            fam = []
            for r in lab_costs:
                for i, _ in r[4]:
                    if i not in fam and i not in (11300000,):
                        fam.append(i)
            item = [i for i in fam if str(i).startswith('113')]
            fam = [i for i in fam if not str(i).startswith('113')]
            if len(fam) != 4 or len(item) != 1:
                fails.append(f'MISMATCH {where}: skill materials {fam} {item}')
                continue
            if not all(tal['materials'][str(i)].startswith(lab['profession']) for i in fam):
                fails.append(f'MISMATCH {where}: class {lab["profession"]}, skill materials {[tal["materials"][str(i)] for i in fam]}')
            cls = out['classes'].setdefault(lab['profession'], {'family': fam, 'item': item[0]})
            if cls != {'family': fam, 'item': item[0]}:
                fails.append(f'MISMATCH {where}: class {lab["profession"]} skill materials differ from another character of the class')
            rank = {i: n + 1 for n, i in enumerate(fam)}
            rank[item[0]] = 'item'
            rank[11300000] = 'shared'

            def counts(items):
                return {str(rank[i]): n for i, n in items}
            skill_rows = [[r[0], r[1], r[2], r[3], counts(r[4])] for r in lab_costs]
            skill_seen.add(json.dumps([[r[1], r[2], r[3], r[4]] for r in skill_rows if r[0] == 1]))
            for s in (2, 3, 4):
                if [r[1:] for r in skill_rows if r[0] == s] != [r[1:] for r in skill_rows if r[0] == 1]:
                    fails.append(f'MISMATCH {where}: skill slot {s} costs differ from slot 1')
            passive = [r for r in skill_rows if r[0] == 5]
            # Talents: lab attributes against the dataset's attribute nodes.
            talents = []
            attrs = tal['attributes'][rid]
            tal_cost_seen.add(json.dumps([[a[0], a[3], counts(a[4])] for a in attrs]))
            for nid, stat, value, oz, items in attrs:
                s = nodes.get(nid)
                ln = lab_nodes[nid]
                if not s:
                    fails.append(f'MISSING {where}: talent node {nid} in characters.json')
                    continue
                if s['level'] != ln['level'] or s['pre'] != ln['pre'] or s['items'] != [(OUNCE, oz)] + [tuple(x) for x in items]:
                    fails.append(f'MISMATCH {where}: talent node {nid}: dataset {s}, lab {ln} {oz} {items}')
                names.add(f'stat:{stat}', s['label'], url, f'{where} node {nid}')
                shown = flat(value) if stat == 'breakBoost' else pct(value)
                if s['shown'] != shown:
                    notes.append(f'DIFFERS {where}: talent node {nid} {stat}: lab {value} ({shown}), dataset {s["shown"]}')
                talents.append({'node': nid, 'stat': stat, 'value': shown, **({'sp': s['shown']} if s['shown'] != shown else {})})
            if sorted(set(nodes) - {n[0] for n in attrs}):
                fails.append(f'MISMATCH {where}: dataset talent nodes {sorted(nodes)}')
            forms.append({'id': rid, 'element': lab['element'], 'profession': lab['profession'], 'stats': c['stats'],
                          'constants': c['constants'], 'tiers': c['tiers'], 'ascension': {'concentrate': mats[0][0], 'second': mats[0][1], 'third': third},
                          'skillRows': skill_rows, 'passive': passive, 'talents': talents,
                          'sp': url, 'spTalents': url, 'ascRows': c['ascension'], 'crisis': c['crisis'], 'exp': c['exp'], 'expTotals': c['expTotals']})
        if not forms:
            continue
        a = forms[0]
        for f in forms[1:]:
            for k in ('stats', 'constants', 'ascension', 'skillRows', 'passive', 'talents', 'crisis'):
                if f[k] != a[k]:
                    fails.append(f'MISMATCH {rec["slug"]}: form {f["id"]} {k} differs from form {a["id"]}; the pages need a table per form')
        lab = roster[a['id']]
        per[rec['slug']] = a
        out['characters'][rec['slug']] = {
            'ids': ids, 'formsCompared': len(forms) > 1, 'element': a['element'], 'class': a['profession'],
            'stats': a['stats'], 'constants': a['constants'], 'ascension': a['ascension'],
            'talents': a['talents'], 'sp': a['sp'], 'spTalents': a['spTalents'],
        }
    if len(exp_seen) != 1:
        fails.append(f'MISMATCH the level-up table differs between characters ({len(exp_seen)} versions)')
    if len(asc_seen) != 1:
        fails.append(f'MISMATCH the ascension counts differ between characters ({len(asc_seen)} versions)')
    if len(skill_seen) != 1:
        fails.append(f'MISMATCH the skill costs differ between characters ({len(skill_seen)} versions)')
    if len(tal_cost_seen) != 1:
        fails.append(f'MISMATCH the talent node costs differ between characters ({len(tal_cost_seen)} versions)')
    if fails:
        report()
    a = next(iter(per.values()))
    # Level-up EXP and 盎司
    exp, totals = a['exp'], a['expTotals']
    if [r[0] for r in exp] != list(range(1, 81)) or exp[-1][1] != 0 or exp[-1][3] != 0:
        fails.append(f'MISMATCH level-up table rows {[r[0] for r in exp][:3]}... last {exp[-1]}')
    for x, y in zip(exp, exp[1:]):
        if y[2] != x[2] + x[1]:
            fails.append(f'MISMATCH level-up table: cumulative EXP at {y[0]}')
    if totals != [sum(r[1] for r in exp), sum(r[3] for r in exp)] or exp[-1][2] != totals[0]:
        fails.append(f'MISMATCH level-up totals {totals}')
    out['exp'], out['expTotal'], out['ounceTotal'] = exp, totals[0], totals[1]
    # Ascension schedule
    tiers = {t['tier']: t for t in a['tiers']}
    if [lv for lv, _ in a['ascRows']] != tal['stageMinLevels'][1:]:
        fails.append(f'MISMATCH ascension levels dataset {[lv for lv, _ in a["ascRows"]]}, lab stageMinLevels {tal["stageMinLevels"]}')
    need = {b['BreakLevel']: b.get('NeedWorldLevel') for b in tal['characterBreaks']}
    for slug, c in per.items():
        if c['crisis'] != a['crisis']:
            fails.append(f'MISMATCH {slug}: Crisis Levels {c["crisis"]}, {next(iter(per))} {a["crisis"]}')
    asc = []
    for n, (lv, items) in enumerate(a['ascRows']):
        t = n  # the tier before this ascension
        if tiers[t]['maxLevel'] != lv or tiers[t + 1]['minLevel'] != lv:
            fails.append(f'MISMATCH ascension at {lv}: dataset tiers {tiers[t]} {tiers[t + 1]}')
        cnt = [c for i, c in items if i != OUNCE]
        third = a['ascension']['third'].index([i for i, _ in items if i != OUNCE][2]) + 1
        if a['crisis'][n] is None or a['crisis'][n] != need.get(t):
            fails.append(f'MISMATCH ascension at {lv}: dataset Crisis Level {a["crisis"][n]}, lab characterBreaks BreakLevel {t}: {need.get(t)}')
        asc.append({'level': lv, 'tier': t + 1, 'crisis': a['crisis'][n], 'capBefore': tiers[t]['maxLevel'], 'capAfter': tiers[t + 1]['maxLevel'],
                    'counts': cnt, 'third': third, 'ounce': dict(items)[OUNCE]})
    out['ascension'] = asc
    # Skill schedule (slot 1, the same for slots 1-4) and the passive's unlock
    out['skill'] = [{'level': r[1], 'ascension': r[2], 'ounce': r[3], 'counts': r[4]} for r in a['skillRows'] if r[0] == 1]
    if [r['level'] for r in out['skill']] != list(range(1, 10)):
        fails.append('MISMATCH skill levels')
    if tal['skillBreaks'][1:] != [r['ascension'] for r in out['skill']]:
        fails.append(f'MISMATCH skillBreaks {tal["skillBreaks"]} against the cost rows')
    p = a['passive']
    if len(p) != 1:
        fails.append(f'MISMATCH passive rows {p}')
    else:
        out['passiveUnlock'] = {'ascension': p[0][2], 'ounce': p[0][3], 'counts': p[0][4], 'node': 5, 'level': lab_nodes[5]['level']}
    # Talent node schedule
    ranks = {**{i: n + 1 for n, i in enumerate(out['classes'][a['profession']]['family'])}, out['classes'][a['profession']]['item']: 'item'}
    out['talentNodes'] = [{'node': x[0], 'level': lab_nodes[x[0]]['level'], 'requires': lab_nodes[x[0]]['pre'], 'ounce': x[3],
                           'counts': {str(ranks[i]): c for i, c in x[4]}} for x in tal['attributes'][a['id']]]
    # Names
    for k, _, _ in STATS:
        out['labels'][k] = names.get(f'stat:{k}')['name']
    out['labels']['ounce'] = names.get(f'item:{OUNCE}')['name']
    stats_used = sorted({t['stat'] for c in out['characters'].values() for t in c['talents']})
    for k in stats_used:
        out['talentStats'][k] = names.get(f'stat:{k}')['name']
    used = {}
    for slug, c in out['characters'].items():
        asc_m = c['ascension']
        for kind, ids in (('concentrate', [asc_m['concentrate']]), ('second', [asc_m['second']]), ('third', asc_m['third'])):
            for n, i in enumerate(ids, 1):
                used.setdefault(i, {'kind': kind, 'rank': n if kind == 'third' else None, 'characters': []})['characters'].append(slug)
        cls = out['classes'][c['class']]
        for n, i in enumerate(cls['family'], 1):
            used.setdefault(i, {'kind': 'skill', 'rank': n, 'characters': []})['characters'].append(slug)
        used.setdefault(cls['item'], {'kind': 'item', 'rank': None, 'characters': []})['characters'].append(slug)
        used.setdefault(11300000, {'kind': 'shared', 'rank': None, 'characters': []})['characters'].append(slug)
    for i, u in sorted(used.items()):
        n = names.get(f'item:{i}')
        if str(i) in tal['materials'] and n['name']['zh-CN'] != tal['materials'][str(i)]:
            fails.append(f'MISMATCH material {i}: dataset {n["name"]["zh-CN"]!r}, lab {tal["materials"][str(i)]!r}')
        u['element'] = next((e for e, x in concentrate.items() if x == i), None)
        out['materials'][str(i)] = {**n, **{k: v for k, v in u.items() if v is not None}}
    missing = set(tal['materials']) - set(out['materials'])
    if missing:
        fails.append(f'MISSING lab skill materials no character uses: {sorted(missing)}')
    out['classes'] = {k: out['classes'][k] for k in sorted(out['classes'])}
    report()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(f"records/progression.json: {len(out['characters'])} characters, {len(out['materials'])} materials, "
          f"{len(out['exp'])} levels, {len(out['ascension'])} ascensions, {len(out['skill'])} skill levels, {len(out['talentNodes'])} talent nodes")


def report():
    fails.extend(build_gametext.fails)  # a rich-text tag left in a name
    for n in notes:
        print(n)
    if fails:
        print('\n'.join(fails), file=sys.stderr)
        sys.exit(f'{len(fails)} failures; records/progression.json not written')


if __name__ == '__main__':
    main()
