"""Fetch the client text of skills, 本性, Motives, gear sets and catalysts into cache/gametext/ (not committed).

Usage: python3 -I pipeline/fetch_gametext.py [--refresh]   (after pipeline/fetch_official.py, which
fetches cache/lab/: the ids to fetch come from the pinned game data)

From https://sp.csxylic.com/ (global client text, data version 1.0.0.25; en, zh-TW, ja, ko and the
zh-CN text in the HTML, the other languages in the page's `<script id="page-i18n">` arrays):
  - /characters/<id>/ for each id of release-roster.json (21): skills, 本性, profession, the stat
    table by level, the level-up EXP and 盎司 table and the 潜质突破 (ascension) materials
    -> cache/gametext/sp/characters/<id>.html
  - /characters/<id>/talents/ for the same 21 ids (2026-12-15): the talent nodes, their stats, unlock
    levels and costs, and the skill level-up costs -> cache/gametext/sp/talents/<id>.html
  - /items/11300000/, /items/11300001/, /items/11300002/ (2026-12-15): the three weekly-boss skill
    materials, whose names no other cached page holds -> cache/gametext/sp/items/<id>.html
    (the other 24 skill and talent material names are read from the Motive pages that link them)
  - /motives/<id>/ for each Motive of release-motives.json (72): name, profession, passive name
    -> cache/gametext/sp/motives/<id>.html
  - /equipment/suit/<id>/ for the gear sets 1-13, /items/720000<id>/ for 14-16 (no suit page):
    name and effect -> cache/gametext/sp/suits/<id>.html
  - /items/<id>/ for each catalyst of release-catalysts.json (21): name and effect
    -> cache/gametext/sp/catalysts/<id>.html
  - /items/<id>/ of one Motive (the item type 动机 in every language) -> cache/gametext/sp/items/<id>.html;
    /equipment/ (the equipment categories 行装, 启示) -> cache/gametext/sp/equipment.html
  - the site's UI strings (labels such as 本性 and 套装 that no page-i18n array holds): the script
    bundle a character page loads, and the `/i18n/<lang>.<hash>.json` files it names for zh, en,
    zhtw, ja and ko -> cache/gametext/sp/ui/
From https://silverpalacearchive.com/ (English Motive effects of all five refinement levels):
  - /motives (to read the build id), /motives/_payload.json?<build> (the list: slug and id of
    every Motive), /motives/<slug>/_payload.json?<build> per Motive (72)
    -> cache/gametext/archive/motives/<slug>.payload.json, and their Motives by id in
    cache/gametext/archive/motives.json
And each site's robots.txt -> cache/gametext/<site>/robots.txt.

robots.txt, read 2026-12-15:
  sp.csxylic.com: `User-agent: *` / `Content-Signal: search=yes,ai-train=no,use=reference` /
    `Allow: /` (Cloudflare-managed; named training crawlers are disallowed, Claude-User is not named).
  silverpalacearchive.com: `User-Agent: *` / `Disallow:` (empty); no Content-Signal.
Only the named pages above are fetched (no crawling), one at a time, at least 1.2 s apart, with a
browser User-Agent. Files already in cache/ are kept unless --refresh is given.
"""
import json
import pathlib
import re
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAB = ROOT / 'cache' / 'lab'
OUT = ROOT / 'cache' / 'gametext'
SP = 'https://sp.csxylic.com'
ARCHIVE = 'https://silverpalacearchive.com'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
REFRESH = '--refresh' in sys.argv
GAP = 1.2
WEEKLY = (11300000, 11300001, 11300002)  # skill materials named on no other fetched page
_last = [0.0]
count = {'sp': 0, 'archive': 0}


def get(url):
    wait = _last[0] + GAP - time.time()
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en,zh;q=0.8'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    finally:
        _last[0] = time.time()


def fetch(site, url, path):
    if path.exists() and not REFRESH:
        return path.read_bytes()
    data = get(url)
    count[site] += 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return data


def load(name):
    return json.loads((LAB / name).read_text())


def sp():
    fetch('sp', f'{SP}/robots.txt', OUT / 'sp' / 'robots.txt')
    for r in load('release-roster.json'):
        fetch('sp', f"{SP}/characters/{r['id']}/", OUT / 'sp' / 'characters' / f"{r['id']}.html")
    for r in load('release-roster.json'):
        fetch('sp', f"{SP}/characters/{r['id']}/talents/", OUT / 'sp' / 'talents' / f"{r['id']}.html")
    for i in WEEKLY:
        fetch('sp', f'{SP}/items/{i}/', OUT / 'sp' / 'items' / f'{i}.html')
    for m in load('release-motives.json')['items']:
        fetch('sp', f"{SP}/motives/{m['id']}/", OUT / 'sp' / 'motives' / f"{m['id']}.html")
    for s in load('release-suits.json'):
        n = int(s['id'])
        url = f'{SP}/equipment/suit/{n}/' if n <= 13 else f'{SP}/items/{72000000 + n}/'
        fetch('sp', url, OUT / 'sp' / 'suits' / f'{n}.html')
    for c in load('release-catalysts.json'):
        fetch('sp', f"{SP}/items/{c['id']}/", OUT / 'sp' / 'catalysts' / f"{c['id']}.html")
    mid = load('release-motives.json')['items'][0]['id']
    fetch('sp', f'{SP}/items/{mid}/', OUT / 'sp' / 'items' / f'{mid}.html')
    fetch('sp', f'{SP}/equipment/', OUT / 'sp' / 'equipment.html')
    page = (OUT / 'sp' / 'characters' / f"{load('release-roster.json')[0]['id']}.html").read_text()
    js = re.search(r'/_astro/Base\.astro_astro_type_script_index_0_lang\.[A-Za-z0-9_-]+\.js', page).group(0)
    bundle = fetch('sp', f'{SP}{js}', OUT / 'sp' / 'ui' / 'base.js').decode()
    if '/i18n/' not in bundle:
        # Since 2026-12-18 the dictionaries' addresses are in an asset manifest the bundle imports.
        manifest = re.search(r'from"\./(asset-manifest\.[A-Za-z0-9_-]+\.js)"', bundle).group(1)
        bundle = fetch('sp', f'{SP}/_astro/{manifest}', OUT / 'sp' / 'ui' / 'asset-manifest.js').decode()
    for lang in ('zh', 'en', 'zhtw', 'ja', 'ko'):
        name = re.search(rf'/i18n/{lang}\.[0-9a-f]+\.json', bundle).group(0)
        fetch('sp', f'{SP}{name}', OUT / 'sp' / 'ui' / f'{lang}.json')


def devalue(raw):
    """A Nuxt payload (devalue: a flat array whose numbers point at other entries) -> plain JSON."""
    d = json.loads(raw)

    def res(i):
        if not isinstance(i, int) or i < 0:
            return i
        v = d[i]
        if isinstance(v, list):
            if v and isinstance(v[0], str):  # ["ShallowReactive", n], ["Set", ...]
                return res(v[1]) if len(v) > 1 else None
            return [res(x) for x in v]
        if isinstance(v, dict):
            return {k: res(x) for k, x in v.items()}
        return v
    return res(0)


def archive():
    fetch('archive', f'{ARCHIVE}/robots.txt', OUT / 'archive' / 'robots.txt')
    html = fetch('archive', f'{ARCHIVE}/motives', OUT / 'archive' / 'motives.html').decode()
    build = re.search(r'_payload\.json\?([0-9a-f-]+)', html).group(1)
    raw = fetch('archive', f'{ARCHIVE}/motives/_payload.json?{build}', OUT / 'archive' / 'motives.payload.json')
    # The list is the payload's one list, or (since 2026-12-17) the `rows` of its one object.
    data = [v for k, v in devalue(raw)['data'].items() if k != 'site']
    lists = [v if isinstance(v, list) else v.get('rows') for v in data if isinstance(v, list) or isinstance(v, dict) and isinstance(v.get('rows'), list)]
    if len(lists) != 1:
        sys.exit('archive: the Motive list payload has no single list')
    # The list's icons do not name every Motive's id (two reuse another's icon): read each page.
    out = {}
    for m in lists[0]:
        raw = fetch('archive', f"{ARCHIVE}/motives/{m['slug']}/_payload.json?{build}", OUT / 'archive' / 'motives' / f"{m['slug']}.payload.json")
        page = next(v for k, v in devalue(raw)['data'].items() if k != 'site')['m']
        # Since 2026-12-17 a page has no id (and art files are shared): such a page is keyed by its
        # slug, and pipeline/build_gametext.py matches it to a Motive by the client's English name.
        key = page.get('id') or page['slug']
        if key in out:
            sys.exit(f"archive: Motive {key} on two pages")
        out[key] = {'id': page.get('id'), 'slug': page['slug'], 'name': page['name'], 'refine': page['refine']}
    want = [m['id'] for m in load('release-motives.json')['items']]
    if all(v['id'] for v in out.values()):
        missing = [i for i in want if i not in out]
        if missing:
            sys.exit(f'archive: no Motive page for {missing}')
    elif len(out) != len(want):
        sys.exit(f'archive: {len(out)} Motive pages for {len(want)} Motives')
    (OUT / 'archive' / 'motives.json').write_text(json.dumps({'build': build, 'motives': out}, ensure_ascii=False, indent=1) + '\n')


def main():
    if not (LAB / 'release-roster.json').exists():
        sys.exit('cache/lab/ is missing: run python3 -I pipeline/fetch_official.py first')
    sp()
    archive()
    print(f"fetched {count['sp']} files from sp.csxylic.com and {count['archive']} from silverpalacearchive.com "
          f"(the rest already in cache/gametext/)")


if __name__ == '__main__':
    main()
