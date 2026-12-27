"""Write records/challenges.json and records/acquaintances.json, and the Reactor rules and Implement slots
in records/systems.json, and enemy base stats, growth and Challenge panels in records/enemies.json
from the client data that mc-ctrl/SilverPalaceWiki publishes in WikiOutput/ at the
commit pinned in records/pins.json (`sp`).

Usage: python3 -I pipeline/build_wikidata.py   (after pipeline/fetch_gametext.py and build_progression.py)

Reads, from the pinned WikiOutput files in cache/gametext/sp/<commit>/: dungeons_wiki_data.json (历练, Challenges), items.json
(item names and their 获取途径), characters.json (同谋 gifts and limits), reactor.json (catalyst rules) and
equipment.json (Implement slots). Reads records/characters.json (released characters) and
records/progression.json (material names, checked). Writes the four records; never edit them by hand.

What is taken (design review by three advisors, 2026-12-25):
- Challenges: the 26 groups the client lists under its five tabs (the dataset's hidden groups are not in
  `Categories`), each stage's name, Crisis Level needed (the stage's unlock condition; the script stops
  unless the condition text says that level), recommended level, enemy level, 精力 (Vitality) cost, weekly
  limit, and the rewards of the client's reward preview (p/droptable/system.json): the items, with a count
  only where the preview gives one. The legacy drop table (s/droptable.json) is not read: it disagrees with
  the preview in 80 stages. A group that a Major Case unlocks keeps the case's name.
- Acquaintances: every gift with its rarity, Trust, Trust for a preferred character, the released
  characters that prefer it, or the one character an exclusive gift is for; the daily limits.
- Reactor: catalysts per character, the Reactor Power each costs, and the team's power cap per Crisis Level.
- Implements: the four slots and the main stat each slot's pieces have.
- Each upgrade material's access paths (获取途径) as the client lists them (items.json `sources`).
Every name is the client's string in en, zh-TW (zhtw), zh-CN (zh), ja and ko; the script stops on a
missing one, an unreleased character, a reward item without a name, or a material name that differs
from records/progression.json.
"""
import json
from decimal import Decimal
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANGS = {'en': 'en', 'zh-TW': 'zhtw', 'zh-CN': 'zh', 'ja': 'ja', 'ko': 'ko'}
TAG = re.compile(r'<[^>]*>')
problems = []


def five(d, what):
    """The client's string in the five languages of the site; a missing one is a problem."""
    out = {}
    for lang, key in LANGS.items():
        s = (d or {}).get(key)
        if not s:
            problems.append(f'{what}: no {lang} string')
            s = ''
        out[lang] = s.strip()
    return out


def load(base, name):
    return json.loads((base / name).read_text())


def challenges(base, items, mats):
    d = load(base, 'dungeons_wiki_data.json')
    used = {}
    tabs = []
    for cat in sorted(d['Categories'], key=lambda c: c['Priority']):
        tab = {'id': cat['CatID'], 'name': five(cat['TabName'], f"tab {cat['CatID']}"), 'groups': []}
        for g in sorted(cat['Groups'], key=lambda g: (g['Priority'], g['GroupID'])):
            unlock = None
            cond = g.get('GroupUnlockCondition') or {}
            text = cond.get('Text') or {}
            if text:
                names = {}
                for lang, key in LANGS.items():
                    m = re.search(r'<Highlight>(.*?)</>', text.get(key, ''))
                    if not m:
                        problems.append(f"group {g['GroupID']}: no case name in the {lang} unlock text")
                        continue
                    names[lang] = m.group(1).strip()
                unlock = {'case': names}
            group = {'id': g['GroupID'], 'name': five(g['GroupName'], f"group {g['GroupID']}"), 'unlock': unlock,
                     'stages': []}
            for x in sorted(g['Dungeons'], key=lambda x: x['Difficult']):
                stage_conds = x['UnlockConditions']['Stage']
                if len(stage_conds) != 1 or not stage_conds[0].get('DangerLevel'):
                    problems.append(f"stage {x['ID']}: not one Crisis Level condition")
                    continue
                crisis = stage_conds[0]['DangerLevel']
                if crisis != x['DangerLevel'] or str(crisis) not in stage_conds[0]['Text'].get('en', ''):
                    problems.append(f"stage {x['ID']}: Crisis Level {crisis} differs from its condition text")
                lim = x['LimitRule']
                weekly = None
                if lim['LimitTypeKey'] == 'week':
                    weekly = {'count': lim['LimitParam'], 'shared': bool(lim['SharedByDungeonType'])}
                elif lim['LimitTypeKey'] != 'none':
                    problems.append(f"stage {x['ID']}: limit kind {lim['LimitTypeKey']}")
                rewards = []
                for r in x['Rewards']['Preview']:
                    i = r['ItemID']
                    if i not in items:
                        problems.append(f"stage {x['ID']}: reward item {i} has no item record")
                        continue
                    used[str(i)] = items[i]
                    rewards.append({'item': str(i)} | ({} if r['CountUnknown'] else {'count': r['Count']}))
                group['stages'].append({
                    'id': x['ID'], 'name': five(x['Name'], f"stage {x['ID']}"), 'crisis': crisis,
                    'recommendedLevel': x['RecommendLevel'], 'enemyLevel': x['MonsterLevel'],
                    'vitality': x['VitalityCost'], 'weekly': weekly, 'rewards': rewards})
            tab['groups'].append(group)
        tabs.append(tab)
    names = {i: five(x['names'], f'item {i}') for i, x in used.items()}
    for i, m in mats.items():
        if i in names and names[i] != m['name']:
            problems.append(f'item {i}: name differs from records/progression.json')
    # where each material of records/progression.json drops: the groups whose preview lists it
    drops = {}
    for tab in tabs:
        for g in tab['groups']:
            for s in g['stages']:
                for r in s['rewards']:
                    if r['item'] in mats:
                        drops.setdefault(r['item'], [])
                        if g['id'] not in drops[r['item']]:
                            drops[r['item']].append(g['id'])
    return {'tabs': tabs, 'items': names, 'materialDrops': drops,
            'stageCount': sum(len(g['stages']) for t in tabs for g in t['groups'])}


def acquaintances(base, items, released):
    ch = load(base, 'characters.json')
    gifts = []
    for g in sorted(ch['affinity_gifts'], key=lambda g: (-g['rarity'], g['kind'] != 'exclusive', g['item_id'])):
        i = g['item_id']
        if i not in items:
            problems.append(f'gift {i}: no item record')
            continue
        def slugs(ids):
            out = []
            for c in ids:
                s = released.get(str(c))
                if not s:
                    problems.append(f'gift {i}: character {c} is not released')
                elif s not in out:
                    out.append(s)
            return out
        gifts.append({'item': str(i), 'name': five(items[i]['names'], f'gift {i}'), 'rarity': g['rarity'],
                      'kind': g['kind'], 'trust': g['basic_exp'],
                      'preferredTrust': g['basic_exp'] + g['extra_exp'] if g['prefer_character_ids'] else None,
                      'preferred': slugs(g['prefer_character_ids']), 'only': slugs(g['limit_character_ids'])})
    r = ch['affinity_rules']
    terms = ch['affinity_ui_terms']
    return {'gifts': gifts,
            'limits': {'perCharacter': r['daily_gift_limit_per_char'], 'all': r['daily_gift_limit_all'],
                       'activityTrust': r['daily_event_cap'], 'maxLevel': r['max_level']},
            'words': {k: five(terms[k], f'term {k}') for k in ('system', 'gifting_guide')}}


def reactor(base):
    r = load(base, 'reactor.json')['config']
    caps = [{'crisis': c['world_level'], 'power': c['max_cost']} for c in r['world_level_caps']]
    return {'perCharacter': r['max_per_character'], 'slotCosts': r['slot_costs'],
            'cumulative': r['cumulative_costs'], 'powerCaps': caps}


def material_sources(items, mats):
    """Each material's 获取途径 (the client's access paths), in the client's order."""
    out = {}
    for i in mats:
        x = items.get(int(i))
        if not x or not x.get('sources'):
            problems.append(f'material {i}: no access path')
            continue
        out[i] = [five(s['names'], f'material {i} access path {s["id"]}') for s in x['sources']]
    return out


def implements(base):
    q = load(base, 'equipment.json')
    slots = []
    for s in q['Slots']:
        if s['ID'] == 5:  # 启示, not an Implement slot
            continue
        mains = {a['Type'] for x in q['SubEquipment'] if x['Slot'] == s['ID'] for a in x['MainAttributes']}
        if len(mains) != 1:
            problems.append(f"slot {s['ID']}: main stats {sorted(mains)}")
            continue
        main = next(a for x in q['SubEquipment'] if x['Slot'] == s['ID'] for a in x['MainAttributes'])
        slots.append({'id': s['ID'], 'name': five(s['Name'], f"slot {s['ID']}"), 'main': main['Type'],
                      'mainName': five(main['Name'], f"stat {main['Type']}")})
    return {'slots': slots}


STATS = ('HP', 'ATK', 'DEF')
UNIT = 10000


def scaled(value, multiplier):
    # Signed four-place fixed point. Keep the fraction through both multiplications.
    product = value * (multiplier or UNIT)
    return clamp((1 if product >= 0 else -1) * (abs(product) // UNIT))


def clamp(value):
    return min(2147483647 * UNIT, max(-2147483648 * UNIT, value))


def stage_stats(stage, battle, row, template, growth):
    a = row.get('Attributes') or {}
    scale = battle.get('AttributeScale') or {}
    level = a.get('Level')
    npc = row['NPCID']
    attr = row.get('FightAttributeOverride') or template['fight_attribute_id']
    source = template
    if attr != template['fight_attribute_id']:
        matches = [v for v in template['variants'] if npc in v['npc_ids'] and v['fight_attribute_id'] == attr]
        source = matches[0] if len(matches) == 1 else {}
    rates = growth.get(level)
    result = {'id': template['id'], 'level': None, 'stats': [None] * 3}
    if (a.get('LevelAmbiguousReason') or level is None or
            level != stage['MonsterLevel'] or level != battle['MonsterLevelID'] or level != a.get('EffectiveLevelID')):
        return result
    result['level'] = level
    if not (a.get('stats_available') and scale.get('ScaleResolved') and a.get('ScaleResolved')
            and rates and not scale.get('ScaleWarning') and not a.get('ScaleWarning')
            and a.get('FightAttributeID') == attr and source.get('growth_id') == a.get('GrowthID') == 101
            and scale.get('EffectiveScaleID') == a.get('EffectiveScaleID')):
        return result
    for i, key in enumerate(STATS):
        base = (source.get('base_stats') or {}).get(key)
        bp = (scale.get('BasisPoints') or {}).get(key)
        rate = (a.get('GrowthRates') or {}).get(key)
        exact = (a.get('FinalStatsExact') or {}).get(key)
        if (base is None or base != (a.get('BaseStats') or {}).get(key) or bp is None or bp != (a.get('ScaleBasisPoints') or {}).get(key)
                or rate is None or exact is None or Decimal(str(rate)) * UNIT != rates[i]):
            continue
        fixed = scaled(clamp(base * rates[i]), bp)
        panel = (1 if fixed >= 0 else -1) * (abs(fixed) // UNIT)
        if fixed == Decimal(str(exact)) * UNIT and panel == (a.get('FinalStats') or {}).get(key):
            result['stats'][i] = panel
    return result


def enemies(base, version):
    data = load(base, 'enemies.json')
    dungeon = load(base, 'dungeons_wiki_data.json')
    if dungeon['_meta']['game_version'] != version or load(base, 'version.json')['version'] != version:
        sys.exit('Enemy data and sp pin versions disagree')
    public = {}
    rows = []
    for x in data['enemies']:
        zh = x['names'].get('zh', '').strip()
        if not x['icon'] or not zh or zh == '临时怪物名称' or zh.startswith('Ext_'):
            continue
        public[x['id']] = x
        if x['has_base_stats'] and x['growth_id'] != 101:
            sys.exit(f"enemy {x['id']}: check new growth table")
        stats = x.get('base_stats') if x['has_base_stats'] else None
        rows.append({'id': x['id'], 'name': five(x['names'], x['id']),
                     'base': [(stats or {}).get(k) for k in STATS]})
    growth = {p['level']: [p[k.lower() + '_bp'] for k in STATS] for p in data['growth_tables']['101']}
    if sorted(growth) != list(range(1, 121)) or len(public) != data['stats']['public_count']:
        sys.exit('Check enemy roster and level coverage')
    stages = {}
    scales = {}
    for cat in dungeon['Categories']:
        for group in cat['Groups']:
            for stage in group['Dungeons']:
                entries = stages[str(stage['ID'])] = []
                for battle in stage['Enemies']:
                    scale = battle.get('AttributeScale') or {}
                    points = (scale.get('BasisPoints') or {}) if scale.get('ScaleResolved') and not scale.get('ScaleWarning') else {}
                    factors = [points.get(k) for k in STATS]
                    if scales.setdefault(str(group['GroupID']), factors) != factors:
                        sys.exit(f"stage {stage['ID']}: stage multipliers differ within group")
                    for row in battle['Enemies']:
                        template = public[row['ArcheTypeID']]
                        if five(row['Name'], row['NPCID']) != five(template['names'], template['id']):
                            problems.append(f"stage {stage['ID']}: enemy name mismatch")
                        entry = stage_stats(stage, battle, row, template, growth)
                        if None in entry['stats']:
                            print('UNKNOWN', stage['ID'], entry)
                        entries.append(entry)
    return {'title': five(data['display_name'], 'enemies'), 'roster': rows, 'growth': growth, 'stages': stages, 'scales': scales}


def main():
    pins = json.loads((ROOT / 'records' / 'pins.json').read_text())
    pin = pins['sp']
    base = ROOT / 'cache' / 'gametext' / 'sp' / pin['commit']
    missing = [f for f in ('version.json', 'enemies.json', 'dungeons_wiki_data.json', 'items.json', 'characters.json', 'reactor.json', 'equipment.json')
               if not (base / f).exists()]
    if missing:
        sys.exit(f"{', '.join(missing)} missing in {base.relative_to(ROOT)}: run python3 -I pipeline/fetch_gametext.py")
    items = {x['id']: x for x in load(base, 'items.json')['items']}
    chars = json.loads((ROOT / 'records' / 'characters.json').read_text())
    released = {c['id']: c['slug'] for c in chars}
    released['1002'] = 'detective'  # the Detective's second form (海基)
    mats = json.loads((ROOT / 'records' / 'progression.json').read_text())['materials']
    about = {'commit': pin['commit'], 'gameVersion': pin['gameVersion'], 'repo': pin['repo'], 'path': pin['path']}
    out = {
        'enemies.json': about | {'file': 'enemies.json'} | enemies(base, pin['gameVersion']),
        'challenges.json': about | {'file': 'dungeons_wiki_data.json'} | challenges(base, items, mats),
        'acquaintances.json': about | {'file': 'characters.json'} | acquaintances(base, items, released),
        'systems.json': about | {'reactor': reactor(base) | {'file': 'reactor.json'},
                                 'implements': implements(base) | {'file': 'equipment.json'},
                                 'materialSources': {'file': 'items.json', 'materials': material_sources(items, mats)}},
    }
    if problems:
        print('\n'.join(problems))
        sys.exit(f'{len(problems)} problems; nothing written')
    for name, data in out.items():
        (ROOT / 'records' / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
        print('wrote records/' + name)


if __name__ == '__main__':
    main()
