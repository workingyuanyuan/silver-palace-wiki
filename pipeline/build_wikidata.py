"""Write records/challenges.json and records/acquaintances.json, and the Reactor rules and Implement slots
in records/systems.json, from the client data that mc-ctrl/SilverPalaceWiki publishes in WikiOutput/ at the
commit pinned in records/pins.json (`sp`).

Usage: python3 -I pipeline/build_wikidata.py   (after pipeline/fetch_gametext.py and build_progression.py)

Reads, from the pinned WikiOutput files in cache/gametext/sp/<commit>/: dungeons_wiki_data.json (历练, Challenges), items.json
(item names and their 获取途径), characters.json (同谋 gifts and limits), reactor.json (catalyst rules) and
equipment.json (Implement slots). Reads records/characters.json (released characters) and
records/progression.json (material names, checked). Writes the three records; never edit them by hand.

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


def main():
    pins = json.loads((ROOT / 'records' / 'pins.json').read_text())
    pin = pins['sp']
    base = ROOT / 'cache' / 'gametext' / 'sp' / pin['commit']
    missing = [f for f in ('dungeons_wiki_data.json', 'items.json', 'characters.json', 'reactor.json', 'equipment.json')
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
