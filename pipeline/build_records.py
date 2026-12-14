"""Build records/characters.json from the official roster and the game data.

Usage: python3 -I pipeline/build_records.py   (after pipeline/fetch_official.py)

- Roster, names, titles, epithets, quotes and introductions: the official site's text table in
  each language (cache/ui/<lang>.json, `characters.<n>.*`), as the site gives them.
- Rarity and element: the game data of `AmicBeam/silver_palace_lab` at the pinned commit
  (cache/lab/release-roster.json), matched by the Simplified name and title.
- A roster entry that the game data's released roster lacks gets no record (fail closed): it is
  printed. The two Detective entries (the protagonist's two forms) become one record.
Stops when a released character of the game data has no roster entry, or a field is empty.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / 'cache'
LANGS = {'en': 'en-us', 'zh-TW': 'zh-tw', 'zh-CN': 'zh-cn', 'ja': 'ja-jp', 'ko': 'ko-kr'}
SEP = re.compile(r'\s*(?:·|・|\||\()\s*')


def split(full):
    """`阿芙·女僕` -> (`阿芙`, `女僕`); `Alf (Maid)` -> (`Alf`, `Maid`); `『灰姑娘』` -> (`『灰姑娘』`, '')."""
    parts = SEP.split(full.strip(), maxsplit=1)
    return parts[0].strip(), (parts[1].rstrip(')').strip() if len(parts) > 1 else '')


def slugify(en_name):
    return re.sub(r'[^a-z0-9]+', '-', en_name.lower().strip('"\'')).strip('-')


def main():
    ui = {k: json.loads((CACHE / 'ui' / f'{v}.json').read_text()) for k, v in LANGS.items()}
    lab = {c['id']: c for c in json.loads((CACHE / 'lab' / 'release-roster.json').read_text())}
    art = json.loads((CACHE / 'art' / 'index.json').read_text())
    by_cn = {}
    for c in lab.values():
        by_cn.setdefault(c['name'], c)
        by_cn.setdefault(c['title'], c)
    n = 0
    records, used = [], set()
    while f'characters.{n}.name' in ui['en']:
        full = {k: ui[k][f'characters.{n}.name'] for k in LANGS}
        cn_name, cn_title = split(full['zh-CN'])
        key = cn_name.strip('“”"『』')
        c = by_cn.get(key) or by_cn.get(cn_title)
        if not c or (cn_title and c['title'] != cn_title and c['name'] != key):
            print(f'left out: roster {n} {full["en"]} (not in the released roster of the game data)')
            n += 1
            continue
        if key == '侦探':
            if any(r['slug'] == 'detective' for r in records):
                # The second form: its epithet and art join the record of the first.
                rec = next(r for r in records if r['slug'] == 'detective')
                rec['forms'].append({'epithet': {k: ui[k][f'characters.{n}.career'] for k in LANGS}, 'art': art[str(n)]})
                used |= {i for i, x in lab.items() if x['title'] == '侦探'}
                n += 1
                continue
        names, titles = {}, {}
        for k in LANGS:
            names[k], titles[k] = split(full[k])
        rec = {
            'slug': 'detective' if key == '侦探' else slugify(names['en']),
            'roster': n,
            'id': c['id'],
            'rarity': c['rarity'],
            'element': c['element'],
            'name': names,
            'title': titles,
            'forms': [{'epithet': {k: ui[k][f'characters.{n}.career'] for k in LANGS}, 'art': art[str(n)]}],
            'quote': {k: ui[k][f'characters.{n}.quote'] for k in LANGS},
            'intro': {k: ui[k][f'characters.{n}.des'] for k in LANGS},
        }
        for field in ('name', 'quote', 'intro'):
            for k, v in rec[field].items():
                if not v.strip():
                    sys.exit(f'empty {field} {k} for {names["en"]}')
        used.add(c['id'])
        records.append(rec)
        n += 1
    missing = set(lab) - used
    if missing:
        sys.exit(f'released in the game data but not on the roster: {sorted(missing)}')
    (ROOT / 'records' / 'characters.json').write_text(json.dumps(records, ensure_ascii=False, indent=1) + '\n')
    print(f'{len(records)} characters')


if __name__ == '__main__':
    main()
