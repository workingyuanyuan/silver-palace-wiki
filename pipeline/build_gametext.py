"""Write records/gametext.json: the game text of skills, 本性, Motives, gear sets and catalysts.

Usage: python3 -I pipeline/build_gametext.py   (after pipeline/fetch_official.py and
pipeline/fetch_gametext.py; without the opencc module it runs itself again under
`uv run --with opencc-python-reimplemented`)

Reads cache/lab/ (the pinned game data, records/pins.json), cache/gametext/sp/ (sp.csxylic.com, the
global client text of version 1.0.0.25) and cache/gametext/archive/ (silverpalacearchive.com).
Per language (AGENTS.md, Decisions; owner, 2026-12-15):
  - zh-CN: the lab's Simplified text, everywhere.
  - Skills: the four slots and the passive skill (sp's fifth tab, 被动技能; its zh-CN text from the
    lab's release-talents.json `passives`, 2026-12-15).
  - en, zh-TW, ja, ko: sp.csxylic.com's string of that language for skill, 本性, gear set and
    catalyst names and text, Motive names, passive names and professions (`page-i18n`; 0 = the
    zh-CN string). Where sp has no string: the Simplified name, on zh-TW its OpenCC s2tw conversion.
  - Gear sets: `threshold`, true where the lab gives the effect a stat threshold (`threshold`).
  - Motive effects (refinement 1-5): en, zh-TW, ja and ko from sp's refinement text (owner's decision
    through advisors, 2026-12-25); silverpalacearchive.com's English is read for comparison
    (`ARCHIVE` notes). A Deep Motive (深层动机, sp: 最高共感 1 阶) has only the levels sp shows, and
    `type` and `refineCap` in its record.

Text is verbatim: sp's HTML is read back to text (`<br>` -> newline, the flavour line's `<span>`
dropped, entities decoded), then only leading and trailing whitespace is stripped and runs of
3+ newlines are collapsed to one blank line. The client's plural template is resolved and nothing
else changed. The grammar found in sp's en strings (39 occurrences, 2026-12-15; no other language
has one): `<n>|plural(one=<singular>,other=<plural>)`, where <n> is a count the template does not
display (the count itself is written before it: `1 1|plural(one=stack,other=stacks)`,
`2 Short 2|plural(one=Dart,other=Darts)`); it shows <singular> when <n> is 1, else <plural>:
`1 stack`, `2 Short Darts`. silverpalacearchive.com shows the same text resolved ("1 stack").

Checks; the script reports every failure and exits 1 (nothing written) on any of the first two:
  - sp's zh-CN string must equal the lab's text for every skill, 本性, gear set and catalyst, and
    the name of each (`MISMATCH`), unless records/sp-differences.json lists that exact sp string
    (`DIFFERS`, reported without failing): sp follows newer clients than the pin, and the pages keep
    the lab's text.
  - The Detective's two forms (lab 1001, 1002) share their skills in every language (`MISMATCH`).
Reported without failing (the text stays as given; never fix it by hand):
  - `NUMBERS`: a text whose numbers (as a multiset) differ from the zh-CN text's.
  - `NAME`: an official name in records/community-names.json (`motives`; `words` 普攻 技能 绝技 奇袭技
    被动技能 against the skill tabs, 动机 催化剂 against item type tags, 行装 启示 against the /equipment/ tabs) that
    differs from sp's string.
  - `FALLBACK`: a name with no string in a language (the Simplified name is used).
"""
import html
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
SP = ROOT / 'cache' / 'gametext' / 'sp'
ARCHIVE = ROOT / 'cache' / 'gametext' / 'archive'
OUT = ROOT / 'records' / 'gametext.json'
LANGS = ('en', 'zh-TW', 'zh-CN', 'ja', 'ko')
SP_KEY = {'en': 'en', 'zh-TW': 'zhtw', 'ja': 'ja', 'ko': 'ko'}
SLOTS = ('普攻', '技能', '绝技', '奇袭技')
PASSIVE = '被动技能'  # the fifth skill tab: its key in records/community-names.json `words` and in a record's `slot`
SP_URL = 'https://sp.csxylic.com'
PLURAL = re.compile(r'(\d+(?:\.\d+)?)\|plural\(one=([^,()]*),other=([^()]*)\)')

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


def from_html(s):
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'</?span[^>]*>', '', s)
    if re.search(r'<[a-zA-Z/][^>]*>', s):
        fails.append(f'MARKUP  a tag left in: {s[:80]!r}')
    return clean(html.unescape(s))


def unplural(s, where):
    def one(m):
        plurals[where] += 1
        return m.group(2) if float(m.group(1)) == 1 else m.group(3)
    out = PLURAL.sub(one, s)
    if '|plural' in out:
        fails.append(f'PLURAL  {where}: a template the grammar does not match: {out[:100]!r}')
    return out


class Page:
    """One sp.csxylic.com page: the zh-CN text of each `data-t`/`data-th` element and its i18n strings."""

    def __init__(self, path):
        self.path = path
        self.h = path.read_text()
        self.i18n = json.loads(re.search(r'<script id="page-i18n" type="application/json">(.*?)</script>', self.h, re.S).group(1))
        self.zh = {}
        for m in re.finditer(r'<(\w+)\b[^>]*?\sdata-th?="(\d+)"[^>]*>(.*?)</\1>', self.h, re.S):
            self.zh.setdefault(int(m.group(2)), m.group(3))

    def text(self, i, where):
        """{lang: text}: zh-CN from the HTML, the others from page-i18n; a missing string is None."""
        out = {'zh-CN': from_html(self.zh[i])}
        for lang, key in SP_KEY.items():
            v = self.i18n[key][i] if i < len(self.i18n[key]) else None
            if v == 0:
                v = self.zh[i]
            out[lang] = unplural(from_html(v), f'{where} {lang}') if isinstance(v, str) and v.strip() else None
        return out

    def h1(self):
        return int(re.search(r'<h1\b[^>]*\sdata-th?="(\d+)"', self.h).group(1))

    def find(self, zh):
        """The first element whose zh-CN text is `zh`."""
        for i, v in self.zh.items():
            if from_html(v) == zh:
                return i
        return None

    def first_prose(self):
        return int(re.search(r'<p class="prose"[^>]*?\sdata-th?="(\d+)"', self.h).group(1))


# Differences between sp's zh-CN and the lab that were read and kept (key: the check's `where`):
# {"text": {where: {"sp": sp string, "why": ...}}}.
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


def character(rid, lab, passive):
    page = Page(SP / 'characters' / f'{rid}.html')
    where = f'character {rid} {lab["name"]}'
    same(f'{where} h1', from_html(page.zh[page.h1()]), lab['name'])
    prof = page.find(lab['profession'])
    if prof is None:
        fails.append(f'MISSING {where}: no element with the profession {lab["profession"]}')
    profession = name_of(page.text(prof, where), lab['profession'], f'{where} profession') if prof is not None else None
    # Skills: the tab panels 0-3 in the order 普攻, 技能, 绝技, 奇袭技; 4 is the passive skill, whose
    # zh-CN name and text are in the lab's release-talents.json `passives`.
    skills = []
    lab_skills = {s['category']: s for s in lab['skills']}
    if set(lab_skills) != set(SLOTS):
        fails.append(f'MISMATCH {where}: lab skill categories {sorted(lab_skills)}')
    panels = re.split(r'<div class="skill-panel-card\b[^"]*" id="skill-panel-', page.h)[1:]
    for n, slot in enumerate(SLOTS):
        p = panels[n]
        if not p.startswith(f'{n}"'):
            fails.append(f'MISSING {where}: skill panel {n}')
            continue
        name_i = int(re.search(r'class="skill-panel-name"[^>]*?\sdata-th?="(\d+)"', p).group(1))
        text_i = int(re.search(r'<p class="prose"[^>]*?\sdata-th?="(\d+)"', p).group(1))
        w = f'{where} {slot}'
        skills.append({'slot': slot,
                       'name': name_of(page.text(name_i, w + ' name'), lab_skills[slot]['name'], w),
                       'text': text_of(page.text(text_i, w), lab_skills[slot]['description'], w)})
    if len(panels) != 5 or not panels[4].startswith('4"'):
        fails.append(f'MISSING {where}: skill panel 4 (the passive skill)')
    elif passive is None:
        fails.append(f'MISSING {where}: no passive in release-talents.json')
    else:
        p = panels[4]
        badge = int(re.search(r'class="skill-panel-type-badge"[^>]*?\sdata-th?="(\d+)"', p).group(1))
        if from_html(page.zh[badge]) != PASSIVE:
            fails.append(f'MISMATCH {where}: skill panel 4 is {from_html(page.zh[badge])!r}, not {PASSIVE}')
        name_i = int(re.search(r'class="skill-panel-name"[^>]*?\sdata-th?="(\d+)"', p).group(1))
        text_i = int(re.search(r'<p class="prose"[^>]*?\sdata-th?="(\d+)"', p).group(1))
        w = f'{where} {PASSIVE}'
        skills.append({'slot': PASSIVE,
                       'name': name_of(page.text(name_i, w + ' name'), passive['name'], w),
                       'text': text_of(page.text(text_i, w), passive['description'], w)})
    # 本性: the cards after the h2 personaLabel, I to VI.
    sec = page.h.split('data-i18n="personaLabel">本性</h2>', 1)
    if len(sec) != 2:
        fails.append(f'MISSING {where}: no 本性 section')
        return profession, skills, []
    sec = sec[1].split('</section>', 1)[0]
    # Each 本性 card is an <article>: its title an h3, its text the prose paragraph after it.
    cards = re.findall(r'<h3 class="persona-item__title"[^>]*?\sdata-th?="(\d+)".*?<p class="prose\b[^"]*"[^>]*?\sdata-th?="(\d+)"', sec, re.S)
    lab_d = sorted(lab['constellations'], key=lambda c: c['level'])
    if len(cards) != 6 or [c['level'] for c in lab_d] != [1, 2, 3, 4, 5, 6]:
        fails.append(f'MISSING {where}: {len(cards)} 本性 cards, lab levels {[c["level"] for c in lab_d]}')
    dupes = []
    for (ni, ti), c in zip(cards, lab_d):
        w = f'{where} 本性 {c["level"]}'
        dupes.append({'level': c['level'], 'name': name_of(page.text(int(ni), w + ' name'), c['name'], w),
                      'text': text_of(page.text(int(ti), w), c['desc'], w)})
    return profession, skills, dupes


def main():
    pins = json.loads((ROOT / 'records' / 'pins.json').read_text())['lab']
    roster = {r['id']: r for r in json.loads((LAB / 'release-roster.json').read_text())}
    recs = json.loads((ROOT / 'records' / 'characters.json').read_text())
    hand = json.loads((ROOT / 'records' / 'community-names.json').read_text())
    passives = json.loads((LAB / 'release-talents.json').read_text())['passives']
    forms = {k: v for k, v in hand['detective_forms'].items() if not k.startswith('_')}
    out = {
        '_about': 'Written by pipeline/build_gametext.py; do not edit. Game text in every page language (en, zh-TW, zh-CN, ja, ko): '
                  'zh-CN the pinned game data (records/pins.json), en/zh-TW/ja/ko the global client text as sp.csxylic.com publishes it '
                  '(data version 1.0.0.25), Motive effects en from silverpalacearchive.com, zh-TW the OpenCC s2tw conversion of the '
                  'Simplified text, ja and ko the Simplified text (AGENTS.md, Decisions). Names with no string in a language: the '
                  'Simplified name, zh-TW its s2tw conversion. `sp`/`archive`: the page each record was read from.',
        'gameVersion': pins['gameVersion'], 'commit': pins['commit'], 'read': '2026-12-15',
        'professions': {}, 'characters': {}, 'motives': [], 'suits': [], 'catalysts': [],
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
            profession, skills, dupes = character(rid, roster[rid], passives.get(rid))
            prof_add(roster[rid]['profession'], profession, f'character {rid}')
            entry['profession'] = roster[rid]['profession']
            if entry['skills'] is None:
                entry['skills'] = skills
            elif skills != entry['skills']:
                fails.append(f'MISMATCH {rec["slug"]}: the skills of form {rid} differ from form {ids[0]}')
            entry['forms'].append({'id': rid, 'dupes': dupes})
            entry['sp'].append(f'{SP_URL}/characters/{rid}/')
        for s in entry['skills']:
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
    for m in json.loads((LAB / 'release-motives.json').read_text())['items']:
        page = Page(SP / 'motives' / f'{m["id"]}.html')
        where = f'motive {m["id"]} {m["name"]}'
        prof = page.find(m['profession'])
        if prof is None:
            fails.append(f'MISSING {where}: no element with the profession {m["profession"]}')
        else:
            prof_add(m['profession'], name_of(page.text(prof, where), m['profession'], f'{where} profession'), where)
        refs = sorted(m['refinements'], key=lambda r: r['level'])
        passive_i = int(re.search(r'class="effect-name"[^>]*?\sdata-th?="(\d+)"', page.h).group(1))
        if len({r['name'] for r in refs}) != 1:
            notes.append(f'PASSIVE {where}: the refinement levels name the passive {sorted({r["name"] for r in refs})}')
        # Each refinement level's text: sp's span (zh-CN checked against the lab), en, zh-TW, ja and ko as
        # sp gives them (owner's decision through advisors, 2026-12-25). A 深层动机 (Deep Motive) shows
        # "最高共感 N 阶" and only those N levels; the lab keeps all 5 rows of its table.
        spans = [int(x) for x in re.findall(r'<span class="effect-desc"[^>]*?\sdata-th?="(\d+)"', page.h)]
        cap = re.search(r'最高共感 (\d+) 阶', page.h)
        cap = int(cap.group(1)) if cap else None
        deep = page.find('深层动机')
        if len(refs) != 5 or not ((len(spans) == 5 and cap is None and deep is None) or (cap == len(spans) and 0 < cap < 5 and deep is not None)):
            fails.append(f'MISSING {where}: {len(refs)} lab and {len(spans)} sp refinement levels, sp cap {cap}, Deep Motive {deep is not None}')
        name = name_of(page.text(page.h1(), where), m['name'], where)
        found = archive.get(m['id']) or by_slug.get(recorded.get(m['id']))
        if found is None:
            named = archive_by_name.get(name['en'], [])
            found = named[0] if len(named) == 1 else None
        arc = {r['lv']: r for r in (found or {'refine': []})['refine']}
        refine = []
        for r, i in zip(refs, spans):
            w = f'{where} R{r["level"]}'
            tx = text_of(page.text(i, w), r['desc'], w)
            check_numbers(w, tx)
            # silverpalacearchive.com's English, read for comparison only
            en = arc.get(r['level'])
            if en is None:
                notes.append(f'ARCHIVE {w}: not on silverpalacearchive.com')
            elif clean(en['desc']) != tx['en']:
                notes.append(f'ARCHIVE {w}: sp {tx["en"]!r}, archive {clean(en["desc"])!r}')
            refine.append(tx)
        out['motives'].append({
            'id': m['id'], 'rarity': m['rarity'], 'profession': m['profession'],
            'name': name,
            'passive': name_of(page.text(passive_i, where + ' passive'), refs[0]['name'], where + ' passive'),
            'refine': refine,
            **({'type': name_of(page.text(deep, where + ' type'), '深层动机', where + ' type'), 'refineCap': cap} if deep is not None else {}),
            'sp': f'{SP_URL}/motives/{m["id"]}/',
            # silverpalacearchive.com's page, kept for the next run's comparison (no page cites it)
            **({'archive': f'https://silverpalacearchive.com/motives/{found["slug"]}'} if found else {}),
        })

    for s in json.loads((LAB / 'release-suits.json').read_text()):
        n = int(s['id'])
        page = Page(SP / 'suits' / f'{n}.html')
        where = f'suit {n} {s["name"]}'
        effect = text_of(page.text(page.first_prose(), where), s['effectText'], where)
        check_numbers(where, effect)
        # sp has a set page (/equipment/suit/<n>/) for sets 1-13 and only the set's item page for 14-16.
        out['suits'].append({'id': s['id'], 'threshold': bool(s.get('threshold')), 'name': name_of(page.text(page.h1(), where), s['name'], where), 'effect': effect,
                             'sp': f'{SP_URL}/equipment/suit/{n}/' if n <= 13 else f'{SP_URL}/items/{72000000 + n}/'})

    for c in json.loads((LAB / 'release-catalysts.json').read_text()):
        page = Page(SP / 'catalysts' / f'{c["id"]}.html')
        where = f'catalyst {c["id"]} {c["name"]}'
        effect = text_of(page.text(page.first_prose(), where), c['desc'], where)
        check_numbers(where, effect)
        out['catalysts'].append({'id': c['id'], 'element': c['element'], 'name': name_of(page.text(page.h1(), where), c['name'], where),
                                 'effect': effect, 'sp': f'{SP_URL}/items/{c["id"]}/'})

    out['professions'] = {k: profs[k] for k in sorted(profs)}

    # Official names kept by hand must agree with sp's strings.
    by_id = {m['id']: m for m in out['motives']}
    for mid, names in hand['motives'].items():
        for lang in SP_KEY:
            if lang in names and by_id[mid]['name'][lang] != names[lang]:
                notes.append(f'NAME    motive {mid} {lang}: community-names.json {names[lang]!r}, sp {by_id[mid]["name"][lang]!r}')
    rex = Page(SP / 'characters' / f"{recs[0]['id']}.html")
    panels = re.split(r'<div class="skill-panel-card\b[^"]*" id="skill-panel-', rex.h)[1:]
    for n, slot in enumerate((*SLOTS, PASSIVE)):
        i = int(re.search(r'class="skill-panel-type-badge"[^>]*?\sdata-th?="(\d+)"', panels[n]).group(1))
        label = rex.text(i, 'slot label')
        for lang in ('zh-CN', *SP_KEY):
            if label[lang] != hand['words'][slot][lang]:
                notes.append(f'NAME    words {slot} {lang}: community-names.json {hand["words"][slot][lang]!r}, sp slot label {label[lang]!r} (zh-CN {label["zh-CN"]!r})')

    # Category words the client names (an item's type tag, the equipment page's tabs).
    for key, path, i in (('动机', SP / 'items' / f"{out['motives'][0]['id']}.html", None),
                         ('催化剂', SP / 'catalysts' / f"{out['catalysts'][0]['id']}.html", None),
                         ('行装', SP / 'equipment.html', 0),
                         ('启示', SP / 'equipment.html', 1)):
        if not path.exists():
            notes.append(f'NAME    words {key}: {path.relative_to(ROOT)} not fetched')
            continue
        pg = Page(path)
        if i is None:
            i = int(re.search(r'<span class="tag"[^>]*?\sdata-th?="(\d+)"', pg.h).group(1))
        label = pg.text(i, f'label {key}')
        if label['zh-CN'] != key:
            fails.append(f'MISMATCH words {key}: sp {path.name} element {i} is {label["zh-CN"]!r}')
        for lang in SP_KEY:
            if label[lang] != hand['words'][key][lang]:
                notes.append(f'NAME    words {key} {lang}: community-names.json {hand["words"][key][lang]!r}, sp {label[lang]!r}')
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
