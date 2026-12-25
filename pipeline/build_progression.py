"""Write records/progression.json: character stats, level-up, ascension, skill and talent costs, materials.

Usage: python3 -I pipeline/build_progression.py   (after pipeline/fetch_official.py, pipeline/fetch_gametext.py
and pipeline/build_gametext.py; without the opencc module it runs itself again under uv, as
build_gametext.py does)

Reads cache/lab/release-roster.json and release-talents.json (the pinned game data, records/pins.json),
cache/gametext/sp/characters/<id>.html, talents/<id>.html, items/<id>.html and motives/<id>.html
(sp.csxylic.com, global client data 1.0.0.25), records/characters.json and records/gametext.json
(each character's lab ids). What each page shows, and from which source (owner and design review,
2026-12-15):
  - Base stats: HP, ATK and DEF at levels 1, 20, 30, ... 80, before and after each ascension, from
    sp's stat table by level (`<script id="char-<id>-data">`), which at 20, 30, ... 70 holds the value
    after the ascension. The value before it is computed: the lab's `rawBase` (release-roster.json)
    times `characterGrowth[level][tier]` (release-talents.json), rounded half up. The six stats that
    do not change with level as sp gives them.
  - Level-up EXP and 盎司 (sp's level-up table, the same on every character page): the row of level N
    is the EXP and 盎司 to go from N to N+1; the cumulative EXP is what reaching N takes from level 1.
  - Ascension (sp's 潜质突破 table): at levels 20 ... 70, three materials and 盎司; the level cap
    before and after each ascension from sp's `tiers`.
  - Skill level-up and the passive skill's unlock (lab `costs`): per level, the ascension needed,
    盎司 and the materials; checked against sp's talents page.
  - Talents (lab `attributes` and `nodes`): 12 stat nodes per character, with the stat, value, unlock
    level, prerequisite and cost; checked against sp's talents page.
  - Names of materials, stats and 盎司: sp's client string in each language (`page-i18n`; 0 = the
    zh-CN string), the zh-CN string of the HTML; a name with no string: the Simplified name, on zh-TW
    its OpenCC s2tw conversion (AGENTS.md, Decisions).

Checks; the script reports every failure and exits 1 (nothing written) on any of them:
  - sp's HP, ATK and DEF at every level of every character equal rawBase x growth (sp's tier, the
    higher one at a boundary), rounded half up.
  - sp's six constant stats equal the lab's baseCombatStats, at every level.
  - The level-up table and the ascension counts and 盎司 are the same on every sp page; the level-up
    totals equal sp's sums; each element has one concentrate.
  - The skill costs (counts, 盎司, ascension) are the same for every slot and character in the lab;
    each class has one material family and one class item; the lab's costs equal sp's talents pages.
  - The talent nodes: the lab's stat, unlock level, prerequisites and cost equal sp's talents page;
    their costs and unlock levels are the same for every character.
  - The Detective's two forms (lab 1001, 1002) have the same stats, ascension, costs and talents
    (the pages show one table; a difference stops the script).
  - A material's name is the same on every sp page that shows it; the lab's Simplified names equal sp's.
Reported without failing (the page says where the sources disagree):
  - `DIFFERS`: a talent value that sp shows otherwise than the lab gives it (sp's display is kept
    in `sp` beside the lab's value).
  - `FALLBACK`: a name with no string in a language.
"""
import json
import pathlib
import re
import sys
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_gametext import from_html, s2tw, LANGS, SP_KEY, SP_URL  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAB = ROOT / 'cache' / 'lab'
SP = ROOT / 'cache' / 'gametext' / 'sp'
OUT = ROOT / 'records' / 'progression.json'
OUNCE = 1  # sp's item id of 盎司
# The stat rows of sp's stat table, in its order, with the lab's baseCombatStats key of each constant one.
STATS = (('hp', '生命值'), ('atk', '攻击力'), ('def', '防御力'), ('critRate', '暴击率'), ('critDmg', '暴击伤害'),
         ('ampRate', '谐振暴击'), ('ampMult', '谐振暴击倍率'), ('ultChargeEff', '提升绝技准备效率'), ('breakBoost', '击破增势'))
CONSTANT = [k for k, _ in STATS[3:]]
# The Crisis Level (危情等级) each ascension needs: sp's ascension rows (since 1.0.0.41) against the
# lab's characterBreaks, whose BreakLevel is the tier before the ascension (owner's decision through
# advisors, 2026-12-25).

fails, notes = [], []


def rnd(x):
    return int(x.quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def num(s):
    return int(s.replace(',', ''))


def shown(v, fmt, i):
    """One of sp's numeric row values as its table displays it."""
    d = Decimal(str(v))
    if fmt == 'percent':
        return f'{d / 100:.2f}%'
    return f'{rnd(d):,}' if i < 3 else flat(v)


def pct(v):
    """A lab fraction as sp shows a percent stat: two decimals."""
    return f'{Decimal(str(v)) * 100:.2f}%'


def flat(v):
    return str(int(v)) if float(v).is_integer() else str(v)


class Page:
    """An sp page: its zh-CN strings by `data-t` index and its page-i18n arrays."""

    def __init__(self, path, url):
        self.path, self.url = path, url
        self.h = path.read_text()
        self.i18n = json.loads(re.search(r'<script id="page-i18n" type="application/json">(.*?)</script>', self.h, re.S).group(1))
        self.zh = {}
        for m in re.finditer(r'<(\w+)\b[^>]*?\sdata-th?="(\d+)"[^>]*>(.*?)</\1>', self.h, re.S):
            self.zh.setdefault(int(m.group(2)), m.group(3))

    def names(self, i):
        """{lang: string} for element i; None where the language has no string."""
        out = {'zh-CN': from_html(self.zh[i])}
        for lang, key in SP_KEY.items():
            v = self.i18n[key][i] if i < len(self.i18n[key]) else None
            if v == 0:
                v = self.zh[i]
            out[lang] = from_html(v) if isinstance(v, str) and v.strip() else None
        return out

    def items(self, html):
        """[(item id, data-t index, count)] of the item links in a piece of this page."""
        return [(int(a), int(t), num(c)) for a, t, c in re.findall(
            r'href="/items/(\d+)/".*?<span class="item-link-name" data-t="(\d+)">[^<]*</span><span class="item-link-count">× ([\d,]+)</span>', html, re.S)]


def full(names, where):
    """Every language filled: a missing string is the Simplified name (zh-TW: s2tw)."""
    out = dict(names)
    for lang in SP_KEY:
        if not out.get(lang):
            out[lang] = s2tw(out['zh-CN']) if lang == 'zh-TW' else out['zh-CN']
            notes.append(f'FALLBACK {where} {lang}: {out[lang]}')
    return {k: out[k] for k in LANGS}


class Names:
    """Names read from sp pages, each kept with the first page it was read from; every later page must agree."""

    def __init__(self):
        self.by = {}

    def add(self, key, page, i, where):
        n = page.names(i)
        if key in self.by:
            if self.by[key]['raw'] != n:
                fails.append(f'NAME    {key}: {page.url} gives {n}, {self.by[key]["sp"]} gives {self.by[key]["raw"]}')
            return
        self.by[key] = {'raw': n, 'sp': page.url, 'where': where}

    def get(self, key):
        x = self.by[key]
        return {'name': full(x['raw'], f'{x["where"]} {key}'), 'sp': x['sp']}


def section(h, label):
    parts = h.split(f'<h2 data-i18n="{label}">', 1)
    if len(parts) != 2:
        return None
    return parts[1].split('</section>', 1)[0]


def char_page(rid, page, roster, growth, names):
    """Stats, constants, level-up table and ascension rows of one sp character page."""
    where = f'character {rid}'
    h = page.h
    data = json.loads(re.search(rf'<script id="char-{rid}-data" type="application/json">(.*?)</script>', h, re.S).group(1))
    tiers = data['tiers']
    table = re.search(rf'<table class="attr-table" id="char-{rid}-table">(.*?)</table>', h, re.S).group(1)
    label_i = [int(x) for x in re.findall(r'<span class="attr-label">.*?<span data-t="(\d+)">', table, re.S)]
    if [from_html(page.zh[i]) for i in label_i] != [zh for _, zh in STATS]:
        fails.append(f'MISMATCH {where}: stat rows {[from_html(page.zh[i]) for i in label_i]}')
        return None
    for (key, _), i in zip(STATS, label_i):
        names.add(f'stat:{key}', page, i, where)
    raw = roster['rawBase']
    rows = {}
    if data.get('numeric'):
        # Since sp 1.0.0.41 the rows hold numbers and `formats`; read them back to the strings the
        # table shows (flat: rounded half up, thousands comma; percent: hundredths, two decimals).
        for row in data['levels']:
            row['values'] = [shown(v, f, i) for i, (v, f) in enumerate(zip(row['values'], data['formats']))]
    for row in data['levels']:
        lv = row['level']
        tier = max(t['tier'] for t in tiers if t['minLevel'] <= lv <= t['maxLevel'])
        g = growth[str(lv)][str(tier)]
        calc = [rnd(Decimal(str(raw[k])) * Decimal(str(g[n]))) for n, k in enumerate(('hp', 'atk', 'def'))]
        got = [num(v) for v in row['values'][:3]]
        if calc != got:
            fails.append(f'MISMATCH {where} level {lv} tier {tier}: sp {got}, rawBase x growth {calc}')
        rows[lv] = (tier, got, row['values'][3:])
    if sorted(rows) != list(range(1, 81)):
        fails.append(f'MISSING {where}: sp levels {sorted(rows)[:3]}...')
    base = roster['baseCombatStats']
    want = [pct(base[k]) if k != 'breakBoost' else flat(base[k]) for k in CONSTANT]
    for lv, (_, _, const) in rows.items():
        if const != want:
            fails.append(f'MISMATCH {where} level {lv}: constant stats sp {const}, lab {want}')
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
    # Level-up EXP and 盎司
    sec = section(h, 'levelUpCostLabel')
    wrap = sec.split('id="lv-cost-wrap"', 1)[1]
    exp = [[num(x) for x in r] for r in re.findall(
        r'<th>(\d+)</th>\s*<td class="mono-num"[^>]*>\s*([\d,]+)\s*</td>\s*<td class="mono-num"[^>]*>\s*([\d,]+)\s*</td>\s*<td class="mono-num"[^>]*>\s*([\d,]+)\s*</td>', wrap)]
    totals = [num(x) for x in re.findall(r'<td class="mono-num"[^>]*>\s*([\d,]+)\s*</td>', sec.split('id="lv-cost-wrap"', 1)[0])[:2]]
    oz = re.search(r'<th data-t="(\d+)">盎司</th>', sec)
    names.add(f'item:{OUNCE}', page, int(oz.group(1)), where)
    # Ascension
    sec = section(h, 'breakthroughLabel')
    asc, crisis = [], []
    # The step's head is the level ("20"; since 1.0.0.41 "Lv.20 · 0 → 1").
    for lv, body in re.findall(r'<tr>\s*<th>(?:Lv\.)?(\d+)\b[^<]*</th>(.*?)</tr>', sec, re.S):
        items = page.items(body)
        if not items:
            continue
        for item, i, _ in items:
            names.add(f'item:{item}', page, i, where)
        asc.append([int(lv), [(a, c) for a, _, c in items]])
        cl = re.search(r'>危情等级 (\d+)<', body)
        crisis.append(int(cl.group(1)) if cl else None)
    return {'tiers': tiers, 'stats': stats, 'constants': {k: v for k, v in zip(CONSTANT, want)}, 'exp': exp, 'expTotals': totals, 'ascension': asc, 'crisis': crisis}


def talents_page(rid, page, names):
    """The talent nodes (stat label, shown value, unlock level, prerequisites, items) and the
    skill nodes' cost rows (node, level reached, ascension shown, items) of an sp talents page."""
    h = page.h
    nodes = {}
    for m in re.finditer(r'<div class="card" id="node-(\d+)">(.*?)(?=<div class="card" id="node-|<nav class="pager">)', h, re.S):
        b = m.group(2)
        st = re.search(r'<span data-t="(\d+)">[^<]*</span>\s*<span class="tag"(?: data-t="(\d+)")?>([^<]*)</span>', b)
        lv = int(re.search(r'data-i18n="characterLevelLabel">[^<]*</span>\s*(\d+)', b).group(1))
        pre = [int(x) for x in re.findall(r'href="#node-(\d+)"', b)]
        items = page.items(b)
        for item, i, _ in items:
            names.add(f'item:{item}', page, i, f'talents {rid}')
        nodes[int(m.group(1))] = {'label': int(st.group(1)), 'shown': st.group(3).strip(), 'level': lv, 'pre': pre,
                                  'items': [(a, c) for a, _, c in items]}
    costs = []
    for m in re.finditer(r'<details class="abyss-layer" id="node-(\d+)">(.*?)</details>', h, re.S):
        for lv, tier, body in re.findall(r'<tr>\s*<th>(\d+)</th>\s*<td class="mono-num"[^>]*>([^<]*)</td>(.*?)</tr>', m.group(2), re.S):
            items = page.items(body)
            for item, i, _ in items:
                names.add(f'item:{item}', page, i, f'talents {rid}')
            costs.append([int(m.group(1)), int(lv), tier.strip(), [(a, c) for a, _, c in items]])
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
    out = {
        '_about': 'Written by pipeline/build_progression.py; do not edit. Character progression of game data 1.0.0.25: base stats, '
                  'level-up EXP and 盎司, ascension, skill and talent costs (sp.csxylic.com, global client data, and the pinned '
                  'Silver Palace Lab data, cross-checked), and the names of materials and stats in each page language (sp\'s client '
                  'strings). Rows: stats [level, ascension tier, HP, ATK, DEF, computed]; exp [level, EXP to the next level, '
                  'cumulative EXP from level 1, 盎司 to the next level]. `sp`: the page a fact or name was read from.',
        'gameVersion': pins['gameVersion'], 'commit': pins['commit'], 'read': '2026-12-15',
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
            cp = Page(SP / 'characters' / f'{rid}.html', f'{SP_URL}/characters/{rid}/')
            tp = Page(SP / 'talents' / f'{rid}.html', f'{SP_URL}/characters/{rid}/talents/')
            c = char_page(rid, cp, lab, growth, names)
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
            # Skill costs (lab) against sp's talents page.
            nodes, sp_costs = talents_page(rid, tp, names)
            lab_costs = tal['costs'][rid]
            want = [[r[0], r[1] + 1 if r[0] <= 4 else r[1], str(r[2]) if r[2] else '—', [(OUNCE, r[3])] + [tuple(x) for x in r[4]]] for r in lab_costs]
            if json.dumps(want) != json.dumps([[a, b, c_, [tuple(x) for x in d]] for a, b, c_, d in sp_costs]):
                fails.append(f'MISMATCH {where}: skill costs of release-talents.json and the sp talents page differ')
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
            # Talents: lab attributes against the sp page.
            talents = []
            attrs = tal['attributes'][rid]
            tal_cost_seen.add(json.dumps([[a[0], a[3], counts(a[4])] for a in attrs]))
            for nid, stat, value, oz, items in attrs:
                s = nodes.get(nid)
                ln = lab_nodes[nid]
                if not s:
                    fails.append(f'MISSING {where}: talent node {nid} on the sp page')
                    continue
                if s['level'] != ln['level'] or s['pre'] != ln['pre'] or s['items'] != [(OUNCE, oz)] + [tuple(x) for x in items]:
                    fails.append(f'MISMATCH {where}: talent node {nid}: sp {s}, lab {ln} {oz} {items}')
                names.add(f'stat:{stat}', tp, s['label'], where)
                shown = flat(value) if stat == 'breakBoost' else pct(value)
                if s['shown'] != shown:
                    notes.append(f'DIFFERS {where}: talent node {nid} {stat}: lab {value} ({shown}), sp shows {s["shown"]}')
                talents.append({'node': nid, 'stat': stat, 'value': shown, **({'sp': s['shown']} if s['shown'] != shown else {})})
            if sorted(set(nodes) - {n[0] for n in attrs}):
                fails.append(f'MISMATCH {where}: sp talent nodes {sorted(nodes)}')
            forms.append({'id': rid, 'element': lab['element'], 'profession': lab['profession'], 'stats': c['stats'],
                          'constants': c['constants'], 'tiers': c['tiers'], 'ascension': {'concentrate': mats[0][0], 'second': mats[0][1], 'third': third},
                          'skillRows': skill_rows, 'passive': passive, 'talents': talents,
                          'sp': cp.url, 'spTalents': tp.url, 'ascRows': c['ascension'], 'crisis': c['crisis'], 'exp': c['exp'], 'expTotals': c['expTotals']})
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
        fails.append(f'MISMATCH the level-up table differs between sp pages ({len(exp_seen)} versions)')
    if len(asc_seen) != 1:
        fails.append(f'MISMATCH the ascension counts differ between sp pages ({len(asc_seen)} versions)')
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
        fails.append(f'MISMATCH ascension levels sp {[lv for lv, _ in a["ascRows"]]}, lab stageMinLevels {tal["stageMinLevels"]}')
    need = {b['BreakLevel']: b.get('NeedWorldLevel') for b in tal['characterBreaks']}
    for slug, c in per.items():
        if c['crisis'] != a['crisis']:
            fails.append(f'MISMATCH {slug}: Crisis Levels {c["crisis"]}, {next(iter(per))} {a["crisis"]}')
    asc = []
    for n, (lv, items) in enumerate(a['ascRows']):
        t = n  # the tier before this ascension
        if tiers[t]['maxLevel'] != lv or tiers[t + 1]['minLevel'] != lv:
            fails.append(f'MISMATCH ascension at {lv}: sp tiers {tiers[t]} {tiers[t + 1]}')
        cnt = [c for i, c in items if i != OUNCE]
        third = a['ascension']['third'].index([i for i, _ in items if i != OUNCE][2]) + 1
        if a['crisis'][n] is None or a['crisis'][n] != need.get(t):
            fails.append(f'MISMATCH ascension at {lv}: sp Crisis Level {a["crisis"][n]}, lab characterBreaks BreakLevel {t}: {need.get(t)}')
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
    for k, _ in STATS:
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
            fails.append(f'MISMATCH material {i}: sp {n["name"]["zh-CN"]!r}, lab {tal["materials"][str(i)]!r}')
        u['element'] = next((e for e, x in concentrate.items() if x == i), None)
        out['materials'][str(i)] = {**n, **{k: v for k, v in u.items() if v is not None}}
    missing = set(tal['materials']) - set(out['materials'])
    if missing:
        fails.append(f'MISSING lab skill materials no character uses: {sorted(missing)}')
    # The three class and shared items: their item pages give the same names.
    for i in (11300000, 11300001, 11300002):
        ip = Page(SP / 'items' / f'{i}.html', f'{SP_URL}/items/{i}/')
        h1 = int(re.search(r'<h1 data-th?="(\d+)"', ip.h).group(1))
        if full(ip.names(h1), f'item page {i}') != out['materials'][str(i)]['name']:
            fails.append(f'MISMATCH item {i}: the item page names it {ip.names(h1)}, the talents page {out["materials"][str(i)]["name"]}')
    out['classes'] = {k: out['classes'][k] for k in sorted(out['classes'])}
    report()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(f"records/progression.json: {len(out['characters'])} characters, {len(out['materials'])} materials, "
          f"{len(out['exp'])} levels, {len(out['ascension'])} ascensions, {len(out['skill'])} skill levels, {len(out['talentNodes'])} talent nodes")


def report():
    for n in notes:
        print(n)
    if fails:
        print('\n'.join(fails), file=sys.stderr)
        sys.exit(f'{len(fails)} failures; records/progression.json not written')


if __name__ == '__main__':
    main()
