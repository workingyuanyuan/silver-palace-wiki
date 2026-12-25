"""Write records/gametext.json: the game text of skills, 本性, Motives, gear sets and catalysts.

Usage: python3 -I pipeline/build_gametext.py   (after pipeline/fetch_official.py and
pipeline/fetch_gametext.py; without the opencc module it runs itself again under
`uv run --with opencc-python-reimplemented`)

Reads cache/lab/ (the pinned game data, records/pins.json `lab`), cache/gametext/sp/<commit>/ (the
SilverPalaceWiki datasets that sp.csxylic.com is built from, at records/pins.json `sp`: global client
text of version 1.0.0.41; characters.json, motives.json, equipment.json, reactor.json, items.json) and
cache/gametext/archive/ (silverpalacearchive.com). Every dataset text is a dict keyed zh (zh-CN), en,
zhtw (zh-TW), ja, ko.
Per language (AGENTS.md, Decisions; owner, 2026-12-15):
  - zh-CN: the lab's Simplified text, everywhere.
  - Skills: the four slots and the passive skill (characters.json `skills`, skill_type 1-4 and 6,
    被动技能; its zh-CN text from the lab's release-talents.json `passives`, 2026-12-15).
  - en, zh-TW, ja, ko: the dataset's string of that language for skill, 本性, gear set and catalyst
    names and text, Motive names, passive names and professions (characters.json `identities`).
    Where it has no string: the Simplified name, on zh-TW its OpenCC s2tw conversion.
  - Gear sets: `threshold`, true where the lab gives the effect a stat threshold (`threshold`).
  - Motive effects (refinement 1-5, motives.json `Effects` `EffectDescriptionFilled`): en, zh-TW, ja
    and ko from the dataset (owner's decision through advisors, 2026-12-25); silverpalacearchive.com's
    English is read for comparison (`ARCHIVE` notes). A Deep Motive (深层动机, MotiveType 2, the type
    name from `motive_type_names`) has only the levels the dataset gives (`MaxRefineLevel`), and `type`
    and `refineCap` in its record.

Text is verbatim: the client's rich-text tags (`<S_White22_0.3>` ... `</>`, the flavour line) are
dropped, then only leading and trailing whitespace is stripped and runs of 3+ newlines are collapsed
to one blank line. The client's plural template is resolved and nothing else changed. The grammar
found in sp's en strings (39 occurrences, 2026-12-15; no other language has one; none in the
datasets at 1.0.0.41): `<n>|plural(one=<singular>,other=<plural>)`, where <n> is a count the
template does not display (the count itself is written before it: `1 1|plural(one=stack,other=stacks)`,
`2 Short 2|plural(one=Dart,other=Darts)`); it shows <singular> when <n> is 1, else <plural>:
`1 stack`, `2 Short Darts`. silverpalacearchive.com shows the same text resolved ("1 stack").

Checks; the script reports every failure and exits 1 (nothing written) on any of the first two:
  - The dataset's zh string must equal the lab's text for every skill, 本性, gear set and catalyst,
    and the name of each (`MISMATCH`), unless records/sp-differences.json lists that exact string
    (`DIFFERS`, reported without failing): the dataset follows newer clients than the pin, and the
    pages keep the lab's text.
  - The Detective's two forms (lab 1001, 1002) share their skills in every language (`MISMATCH`).
Reported without failing (the text stays as given; never fix it by hand):
  - `NUMBERS`: a text whose numbers (as a multiset) differ from the zh-CN text's.
  - `NAME`: an official name in records/community-names.json (`motives`; `words` 普攻 技能 绝技 奇袭技
    被动技能 against the skill slots' type names, 动机 催化剂 against the item types of items.json,
    行装 启示 against equipment.json `display_names`) that differs from the dataset's string.
  - `FALLBACK`: a name with no string in a language (the Simplified name is used).
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAB = ROOT / 'cache' / 'lab'
ARCHIVE = ROOT / 'cache' / 'gametext' / 'archive'
OUT = ROOT / 'records' / 'gametext.json'
LANGS = ('en', 'zh-TW', 'zh-CN', 'ja', 'ko')
SP_KEY = {'en': 'en', 'zh-TW': 'zhtw', 'ja': 'ja', 'ko': 'ko'}
SLOTS = ('普攻', '技能', '绝技', '奇袭技')
PASSIVE = '被动技能'  # the fifth skill tab: its key in records/community-names.json `words` and in a record's `slot`
SKILL_TYPE = {1: '普攻', 2: '技能', 3: '绝技', 4: '奇袭技', 6: PASSIVE}  # characters.json skill_type
PLURAL = re.compile(r'(\d+(?:\.\d+)?)\|plural\(one=([^,()]*),other=([^()]*)\)')
# The client's rich-text tags: an opening `<Name>` (ASCII, such as <S_White22_0.3>) and the closing `</>`.
# Other angle brackets are text (ko writes a title as <신데렐라>).
TAG = re.compile(r'<[A-Za-z_][A-Za-z0-9_.]*>|</>')
PIN = json.loads((ROOT / 'records' / 'pins.json').read_text())['sp']
SP = ROOT / 'cache' / 'gametext' / 'sp' / PIN['commit']


def sp_url(file):
    """The dataset file at the pinned commit, as pages cite it."""
    return f"https://github.com/{PIN['repo']}/blob/{PIN['commit']}/{PIN['path']}/{file}"


def sp_load(file):
    path = SP / file
    if not path.exists():
        sys.exit(f'{path.relative_to(ROOT)} is missing: run python3 -I pipeline/fetch_gametext.py first')
    return json.loads(path.read_text())


_CC = {}
fails, notes = [], []
plurals = Counter()


def cc(config):
    """OpenCC s2tw; without the module, run the running script (this one, or one that imports it)
    again under uv with it."""
    if config not in _CC:
        try:
            from opencc import OpenCC
        except ImportError:
            if os.environ.get('BUILD_GAMETEXT_UV'):
                sys.exit('no opencc module even under uv')
            uv = shutil.which('uv')
            if not uv:
                sys.exit('needs the opencc module: uv run --with opencc-python-reimplemented python3 pipeline/build_gametext.py')
            r = subprocess.run([uv, 'run', '--quiet', '--no-project', '--with', 'opencc-python-reimplemented',
                                'python3', '-I', str(pathlib.Path(sys.argv[0]).resolve()), *sys.argv[1:]],
                               env={**os.environ, 'BUILD_GAMETEXT_UV': '1'})
            sys.exit(r.returncode)
        _CC[config] = OpenCC(config)
    return _CC[config]


def s2tw(s):
    return cc('s2tw').convert(s)


def clean(s):
    """Strip only leading and trailing whitespace; collapse runs of 3+ newlines."""
    return re.sub(r'\n{3,}', '\n\n', s.strip())


def from_client(s, where):
    """A dataset string as the game shows it: rich-text tags dropped, then clean()."""
    out = TAG.sub('', s)
    if re.search(r'</?[A-Za-z_][^>]*>', out):
        fails.append(f'MARKUP  {where}: a tag left in: {out[:80]!r}')
    return clean(out)


def unplural(s, where):
    def one(m):
        plurals[where] += 1
        return m.group(2) if float(m.group(1)) == 1 else m.group(3)
    out = PLURAL.sub(one, s)
    if '|plural' in out:
        fails.append(f'PLURAL  {where}: a template the grammar does not match: {out[:100]!r}')
    return out


def texts(d, where):
    """{lang: text} of a dataset text dict: zh-CN from `zh`, the others from their keys (plural templates
    resolved); a missing or empty string is None."""
    out = {'zh-CN': from_client(d.get('zh') or '', f'{where} zh-CN')}
    for lang, key in SP_KEY.items():
        v = d.get(key)
        out[lang] = unplural(from_client(v, f'{where} {lang}'), f'{where} {lang}') if isinstance(v, str) and v.strip() else None
    return out


# Differences between the dataset's zh and the lab that were read and kept (key: the check's `where`):
# {"text": {where: {"sp": the dataset string, "why": ...}}}.
KNOWN = json.loads((ROOT / 'records' / 'sp-differences.json').read_text())


def same(where, sp_zh, lab):
    if sp_zh != clean(lab) and KNOWN['text'].get(where, {}).get('sp') == sp_zh:
        notes.append(f'DIFFERS {where}: sp {sp_zh!r}, lab kept')
    elif sp_zh != clean(lab):
        fails.append(f'MISMATCH {where}:\n    sp : {sp_zh!r}\n    lab: {clean(lab)!r}')


def name_of(texts, lab_zh, where):
    """A name in every language: sp's string, else the Simplified name (zh-TW: s2tw)."""
    same(f'{where} name', texts['zh-CN'], lab_zh)
    out = {'zh-CN': lab_zh}
    for lang in SP_KEY:
        if texts[lang]:
            out[lang] = texts[lang]
        else:
            out[lang] = s2tw(lab_zh) if lang == 'zh-TW' else lab_zh
            notes.append(f'FALLBACK {where} {lang}: {out[lang]}')
    return {k: out[k] for k in LANGS}


def text_of(texts, lab_zh, where):
    same(where, texts['zh-CN'], lab_zh)
    out = {'zh-CN': clean(lab_zh)}
    for lang in SP_KEY:
        if not texts[lang]:
            fails.append(f'MISSING {where} {lang}: no string')
        out[lang] = texts[lang]
    return {k: out[k] for k in LANGS}




# ---------------------------------------------------------------- Markdown
# build_pages.py, build_items.py and check_prose.py write and read game text with these, so it is
# written one way everywhere; scripts/check-gametext.mjs reads it back.

def esc(s):
    """Markdown escaping of game text: the characters Markdown would read as markup."""
    for ch in '\\`*_[]<>|~':
        s = s.replace(ch, '\\' + ch)
    out = []
    for line in s.split('\n'):
        if (line[:1] and line[:1] in '#+-=') or (line[:1].isdigit() and line.lstrip('0123456789')[:1] in '.)'):
            line = '\\' + line
        out.append(line)
    return '\n'.join(out)


def quoted(s):
    """Game text as a block quote: a line break ends a line with a backslash, a blank line is `>`."""
    out = []
    for para in re.split(r'\n\s*\n', s):
        lines = esc(para).split('\n')
        out.append('\n'.join('> ' + x + ('\\' if k < len(lines) - 1 and x else '') for k, x in enumerate(lines)))
    return '\n>\n'.join(out)


def inline(s):
    """Game text on one line (a table cell): line breaks become spaces."""
    return ' '.join(x for x in esc(s).split('\n') if x.strip())


def load_record():
    return json.loads(OUT.read_text()) if OUT.exists() else None


def page_texts(rel, lang, rec=None):
    """The game text a page shows, as plain strings (names and texts, every line, and each text
    joined on one line as a table cell shows it). `rel`: the page's path without its language,
    such as `characters/rex` or `systems/motives`; `lang`: en, zh-TW, zh-CN, ja, ko."""
    rec = rec or load_record()
    if not rec:
        return []
    out = []

    def add(t):
        t = t[lang]
        out.append(t)
        out.extend(x for x in t.split('\n') if x.strip())
        out.append(' '.join(x for x in t.split('\n') if x.strip()))
    m = re.fullmatch(r'characters/([a-z0-9-]+)', rel)
    if m and m.group(1) in rec['characters']:
        c = rec['characters'][m.group(1)]
        add(rec['professions'][c['profession']])
        for s in c['skills']:
            add(s['name'])
            add(s['text'])
        for f in c['forms']:
            for d in f['dupes']:
                add(d['name'])
                add(d['text'])
    elif rel == 'systems/motives':
        for mo in rec['motives']:
            add(mo['name'])
            add(mo['passive'])
            add(rec['professions'][mo['profession']])
            for r in mo['refine']:
                add(r)
    elif rel == 'systems/gear-sets':
        for x in rec['suits']:
            add(x['name'])
            add(x['effect'])
    elif rel == 'systems/catalysts':
        for x in rec['catalysts']:
            add(x['name'])
            add(x['effect'])
    return sorted({t for t in out if t.strip()}, key=len, reverse=True)


def numbers(s):
    s = re.sub(r'(?<=\d),(?=\d{3}\b)', '', s)
    return Counter(re.findall(r'\d+(?:\.\d+)?', s))


def check_numbers(where, texts):
    ref = numbers(texts['zh-CN'])
    for lang in ('en', 'zh-TW', 'ja', 'ko'):
        got = numbers(texts[lang] or '')
        if got != ref:
            extra, lack = got - ref, ref - got
            notes.append(f'NUMBERS {where} {lang}: ' + ', '.join(
                ([f'+{" ".join(sorted(extra.elements()))}'] if extra else []) + ([f'-{" ".join(sorted(lack.elements()))}'] if lack else [])))




def identity_names(ident, zh, where):
    """A class (profession) in every language, from characters.json `identities`."""
    if ident is None:
        fails.append(f'MISSING {where}: no identity in characters.json')
        return None
    if from_client(ident['names']['zh'], where) != zh:
        fails.append(f'MISMATCH {where}: identity {ident["id"]} is {ident["names"]["zh"]!r}, lab profession {zh!r}')
        return None
    return name_of(texts(ident['names'], where), zh, f'{where} profession')


def character(rid, lab, passive, c, identities):
    """Profession, skills and 本性 of one character (lab id `rid`) from its characters.json record `c`."""
    where = f'character {rid} {lab["name"]}'
    same(f'{where} h1', from_client(c['names']['zh'], where), lab['name'])
    profession = identity_names(identities.get(c['identity_id']), lab['profession'], where)
    # Skills: skill_type 1-4 are 普攻, 技能, 绝技, 奇袭技; 6 is the passive skill, whose zh-CN name and
    # text are in the lab's release-talents.json `passives`.
    skills = []
    lab_skills = {s['category']: s for s in lab['skills']}
    if set(lab_skills) != set(SLOTS):
        fails.append(f'MISMATCH {where}: lab skill categories {sorted(lab_skills)}')
    by_type = {}
    for s in c['skills']:
        if s['skill_type'] in by_type:
            fails.append(f'MISMATCH {where}: two skills of skill_type {s["skill_type"]}')
        by_type[s['skill_type']] = s
    if sorted(by_type) != sorted(SKILL_TYPE):
        fails.append(f'MISSING {where}: skill types {sorted(by_type)}, not {sorted(SKILL_TYPE)}')
    for t, slot in SKILL_TYPE.items():
        s = by_type.get(t)
        if s is None:
            continue
        w = f'{where} {slot}'
        if slot == PASSIVE:
            if from_client(s['type_names']['zh'], w) != PASSIVE:
                fails.append(f'MISMATCH {where}: skill_type {t} is {s["type_names"]["zh"]!r}, not {PASSIVE}')
            if passive is None:
                fails.append(f'MISSING {where}: no passive in release-talents.json')
                continue
            lab_name, lab_text = passive['name'], passive['description']
        else:
            lab_name, lab_text = lab_skills[slot]['name'], lab_skills[slot]['description']
        skills.append({'slot': slot,
                       'name': name_of(texts(s['name'], w + ' name'), lab_name, w),
                       'text': text_of(texts(s['intro'], w), lab_text, w)})
    # 本性: `persona`, points 1 to 6.
    cards = sorted(c['persona'], key=lambda p: p['point'])
    lab_d = sorted(lab['constellations'], key=lambda c: c['level'])
    if [p['point'] for p in cards] != [1, 2, 3, 4, 5, 6] or [c['level'] for c in lab_d] != [1, 2, 3, 4, 5, 6]:
        fails.append(f'MISSING {where}: 本性 points {[p["point"] for p in cards]}, lab levels {[c["level"] for c in lab_d]}')
    dupes = []
    for p, d in zip(cards, lab_d):
        w = f'{where} 本性 {d["level"]}'
        dupes.append({'level': d['level'], 'name': name_of(texts(p['names'], w + ' name'), d['name'], w),
                      'text': text_of(texts(p['descriptions'], w), d['desc'], w)})
    return profession, skills, dupes


def main():
    pins = json.loads((ROOT / 'records' / 'pins.json').read_text())['lab']
    roster = {r['id']: r for r in json.loads((LAB / 'release-roster.json').read_text())}
    recs = json.loads((ROOT / 'records' / 'characters.json').read_text())
    hand = json.loads((ROOT / 'records' / 'community-names.json').read_text())
    passives = json.loads((LAB / 'release-talents.json').read_text())['passives']
    forms = {k: v for k, v in hand['detective_forms'].items() if not k.startswith('_')}
    chars = sp_load('characters.json')
    motives_data = sp_load('motives.json')
    equipment = sp_load('equipment.json')
    reactor = sp_load('reactor.json')
    items = {x['id']: x for x in sp_load('items.json')['items']}
    by_char = {str(c['id']): c for c in chars['characters']}
    identities = {x['id']: x for x in chars['identities']}
    out = {
        '_about': 'Written by pipeline/build_gametext.py; do not edit. Game text in every page language (en, zh-TW, zh-CN, ja, ko): '
                  'zh-CN the pinned game data (records/pins.json lab), en/zh-TW/ja/ko the global client text of the SilverPalaceWiki '
                  'datasets that sp.csxylic.com is built from (records/pins.json sp, `spData`), Motive effects included '
                  '(AGENTS.md, Decisions). Names with no string in a language: the Simplified name, zh-TW its s2tw conversion. '
                  '`sp`: the dataset file each record was read from; `professionsSp`: the file of the class names; `archive`: '
                  'the silverpalacearchive.com page a Motive was compared with.',
        'gameVersion': pins['gameVersion'], 'commit': pins['commit'], 'read': '2026-12-15',
        'spData': {'repo': PIN['repo'], 'commit': PIN['commit'], 'gameVersion': PIN['gameVersion']},
        'professions': {}, 'professionsSp': sp_url('characters.json'), 'characters': {}, 'motives': [], 'suits': [], 'catalysts': [],
    }
    profs = {}

    def prof_add(zh, names, where):
        if names is None:
            return
        if zh in profs and profs[zh] != names:
            notes.append(f'PROFESSION {where}: {names} differs from {profs[zh]}')
        profs.setdefault(zh, names)

    for rec in recs:
        ids = [rec['id']] if len(rec['forms']) == 1 else sorted((i for i in forms), key=lambda i: forms[i])
        entry = {'ids': ids, 'profession': None, 'skills': None, 'forms': [], 'sp': []}
        for rid in ids:
            if rid not in by_char:
                fails.append(f'MISSING character {rid}: not in characters.json')
                continue
            profession, skills, dupes = character(rid, roster[rid], passives.get(rid), by_char[rid], identities)
            prof_add(roster[rid]['profession'], profession, f'character {rid}')
            entry['profession'] = roster[rid]['profession']
            if entry['skills'] is None:
                entry['skills'] = skills
            elif skills != entry['skills']:
                fails.append(f'MISMATCH {rec["slug"]}: the skills of form {rid} differ from form {ids[0]}')
            entry['forms'].append({'id': rid, 'dupes': dupes})
            entry['sp'].append(sp_url('characters.json'))
        for s in entry['skills'] or []:
            check_numbers(f'{rec["slug"]} {s["slot"]}', s['text'])
        for f in entry['forms']:
            for d in f['dupes']:
                check_numbers(f'{rec["slug"]} ({f["id"]}) 本性 {d["level"]}', d['text'])
        out['characters'][rec['slug']] = entry

    archive = json.loads((ARCHIVE / 'motives.json').read_text())['motives']
    # Since 2026-12-17 the archive's pages carry no id (pipeline/fetch_gametext.py keys them by slug):
    # a Motive's page is then the one this record already names (matched by page id at 1.0.0.25), and
    # a Motive the record lacks is matched by the client's English name, which the archive's own names
    # differ from for some Motives.
    by_slug = {v['slug']: v for v in archive.values()}
    recorded = {x['id']: x['archive'].rsplit('/', 1)[1] for x in json.loads(OUT.read_text()).get('motives', []) if x.get('archive')} if OUT.exists() else {}
    archive_by_name = {}
    for v in archive.values():
        archive_by_name.setdefault(v['name'], []).append(v)
    by_motive = {str(x['ID']): x for x in motives_data['motives']}
    for m in json.loads((LAB / 'release-motives.json').read_text())['items']:
        where = f'motive {m["id"]} {m["name"]}'
        x = by_motive.get(m['id'])
        if x is None:
            fails.append(f'MISSING {where}: not in motives.json')
            continue
        prof_add(m['profession'], identity_names(identities.get(x['Identity']), m['profession'], where), where)
        refs = sorted(m['refinements'], key=lambda r: r['level'])
        if len({r['name'] for r in refs}) != 1:
            notes.append(f'PASSIVE {where}: the refinement levels name the passive {sorted({r["name"] for r in refs})}')
        # Each refinement level's text: the dataset's filled effect (zh checked against the lab), en, zh-TW,
        # ja and ko as given (owner's decision through advisors, 2026-12-25). A 深层动机 (Deep Motive,
        # MotiveType 2) has MaxRefineLevel N and only those N levels; the lab keeps all 5 rows of its table.
        effects = sorted(x['Effects'], key=lambda e: e['RefineLevel'])
        deep = x['MotiveType'] == 2
        cap = x['MaxRefineLevel']
        levels = [e['RefineLevel'] for e in effects]
        if x['MotiveType'] not in (1, 2) or levels != list(range(1, len(effects) + 1)) or x['AllowedRefineLevels'] != levels:
            fails.append(f'MISMATCH {where}: MotiveType {x["MotiveType"]}, effect levels {levels}, allowed {x["AllowedRefineLevels"]}')
        if len(refs) != 5 or not ((len(effects) == 5 and cap == 5 and not deep) or (deep and cap == len(effects) and 0 < cap < 5)):
            fails.append(f'MISSING {where}: {len(refs)} lab and {len(effects)} dataset refinement levels, MaxRefineLevel {cap}, Deep Motive {deep}')
        name = name_of(texts(x['Name'], where), m['name'], where)
        found = archive.get(m['id']) or by_slug.get(recorded.get(m['id']))
        if found is None:
            named = archive_by_name.get(name['en'], [])
            found = named[0] if len(named) == 1 else None
        arc = {r['lv']: r for r in (found or {'refine': []})['refine']}
        refine = []
        for r, e in zip(refs, effects):
            w = f'{where} R{r["level"]}'
            tx = text_of(texts(e['EffectDescriptionFilled'], w), r['desc'], w)
            check_numbers(w, tx)
            # silverpalacearchive.com's English, read for comparison only
            en = arc.get(r['level'])
            if en is None:
                notes.append(f'ARCHIVE {w}: not on silverpalacearchive.com')
            elif clean(en['desc']) != tx['en']:
                notes.append(f'ARCHIVE {w}: sp {tx["en"]!r}, archive {clean(en["desc"])!r}')
            refine.append(tx)
        passive = effects[0]['EffectName'] if effects else {}
        if any(e['EffectName'] != passive for e in effects):
            notes.append(f'PASSIVE {where}: the dataset names the passive differently by level')
        type_names = motives_data['motive_type_names'].get(str(x['MotiveType']), {})
        if deep and from_client(type_names.get('zh', ''), where) != '深层动机':
            fails.append(f'MISMATCH {where}: motive_type_names {x["MotiveType"]} is {type_names.get("zh")!r}, not 深层动机')
        out['motives'].append({
            'id': m['id'], 'rarity': m['rarity'], 'profession': m['profession'],
            'name': name,
            'passive': name_of(texts(passive, where + ' passive'), refs[0]['name'], where + ' passive'),
            'refine': refine,
            **({'type': name_of(texts(type_names, where + ' type'), '深层动机', where + ' type'), 'refineCap': cap} if deep else {}),
            'sp': sp_url('motives.json'),
            # silverpalacearchive.com's page, kept for the next run's comparison (no page cites it)
            **({'archive': f'https://silverpalacearchive.com/motives/{found["slug"]}'} if found else {}),
        })

    suits = {str(s['SuitID']): s for s in equipment['Suits']}
    for s in json.loads((LAB / 'release-suits.json').read_text()):
        n = int(s['id'])
        where = f'suit {n} {s["name"]}'
        x = suits.get(str(n))
        if x is None:
            fails.append(f'MISSING {where}: not in equipment.json')
            continue
        if len(x['Descriptions']) != 1 or x['Descriptions'][0] != x['Description']:
            fails.append(f'MISMATCH {where}: equipment.json gives {len(x["Descriptions"])} effects ({x["PieceCounts"]} pieces)')
        effect = text_of(texts(x['Description'], where), s['effectText'], where)
        check_numbers(where, effect)
        out['suits'].append({'id': s['id'], 'threshold': bool(s.get('threshold')), 'name': name_of(texts(x['Name'], where), s['name'], where), 'effect': effect,
                             'sp': sp_url('equipment.json')})

    cats = {str(c['id']): c for c in reactor['catalysts']}
    for c in json.loads((LAB / 'release-catalysts.json').read_text()):
        where = f'catalyst {c["id"]} {c["name"]}'
        x = cats.get(c['id'])
        if x is None:
            fails.append(f'MISSING {where}: not in reactor.json')
            continue
        effect = text_of(texts(x['descriptions'], where), c['desc'], where)
        check_numbers(where, effect)
        out['catalysts'].append({'id': c['id'], 'element': c['element'], 'name': name_of(texts(x['names'], where), c['name'], where),
                                 'effect': effect, 'sp': sp_url('reactor.json')})

    out['professions'] = {k: profs[k] for k in sorted(profs)}

    # Official names kept by hand must agree with the dataset's strings.
    by_id = {m['id']: m for m in out['motives']}
    for mid, names in hand['motives'].items():
        for lang in SP_KEY:
            if lang in names and by_id[mid]['name'][lang] != names[lang]:
                notes.append(f'NAME    motive {mid} {lang}: community-names.json {names[lang]!r}, dataset {by_id[mid]["name"][lang]!r}')
    rex = {s['skill_type']: s for s in by_char[recs[0]['id']]['skills']}
    for t, slot in SKILL_TYPE.items():
        label = texts(rex[t]['type_names'], 'slot label')
        for lang in ('zh-CN', *SP_KEY):
            if label[lang] != hand['words'][slot][lang]:
                notes.append(f'NAME    words {slot} {lang}: community-names.json {hand["words"][slot][lang]!r}, dataset slot label {label[lang]!r} (zh-CN {label["zh-CN"]!r})')

    # Category words the client names: the item type of a Motive and of a catalyst (items.json), and the
    # equipment categories (equipment.json `display_names`: sub 行装, main 启示).
    first_cat = out['catalysts'][0]['id'] if out['catalysts'] else None
    for key, d, what in (('动机', items.get(int(out['motives'][0]['id']), {}).get('type', {}).get('names'), f"items.json {out['motives'][0]['id']} type"),
                         ('催化剂', items.get(int(first_cat), {}).get('type', {}).get('names') if first_cat else None, f'items.json {first_cat} type'),
                         ('行装', equipment['display_names'].get('sub'), 'equipment.json display_names.sub'),
                         ('启示', equipment['display_names'].get('main'), 'equipment.json display_names.main')):
        if not d:
            fails.append(f'MISSING words {key}: no {what}')
            continue
        label = texts(d, f'label {key}')
        if label['zh-CN'] != key:
            fails.append(f'MISMATCH words {key}: {what} is {label["zh-CN"]!r}')
        for lang in SP_KEY:
            if label[lang] != hand['words'][key][lang]:
                notes.append(f'NAME    words {key} {lang}: community-names.json {hand["words"][key][lang]!r}, dataset {label[lang]!r}')
    for n in notes:
        print(n)
    print(f'plural templates resolved: {sum(plurals.values())} in {len(plurals)} strings')
    if fails:
        print('\n'.join(fails), file=sys.stderr)
        sys.exit(f'{len(fails)} failures; records/gametext.json not written')
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(f"records/gametext.json: {len(out['characters'])} characters, {len(out['motives'])} Motives, "
          f"{len(out['suits'])} gear sets, {len(out['catalysts'])} catalysts")


if __name__ == '__main__':
    main()
