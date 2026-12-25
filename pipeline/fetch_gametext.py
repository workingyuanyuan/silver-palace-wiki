"""Fetch the client text and data of skills, 本性, Motives, gear sets, catalysts and progression into
cache/gametext/ (not committed).

Usage: python3 -I pipeline/fetch_gametext.py [--refresh]   (after pipeline/fetch_official.py, which
fetches cache/lab/)

From GitHub `mc-ctrl/SilverPalaceWiki` (the JSON datasets that https://sp.csxylic.com/ is built from:
global client data and text, every text a dict keyed zh, en, ko, zhtw, ja, ...), at the commit in
records/pins.json `sp`, through https://raw.githubusercontent.com/<repo>/<commit>/<path>/<file>:
  - each file of `sp.files` in `sp.path` (WikiOutput/): characters.json (skills, 本性, classes, stats,
    level-up, ascension and talent costs), motives.json, equipment.json (gear sets, the equipment
    categories 行装 and 启示), reactor.json (catalysts), items.json (material names, item types, access paths), dungeons_wiki_data.json (Challenges;
    pipeline/build_wikidata.py)
    -> cache/gametext/sp/<commit>/<file>
  - wiki/public/version.json, whose `version` must equal `sp.gameVersion`
    -> cache/gametext/sp/<commit>/version.json
  A moved pin is another folder, so it is fetched again.
From https://silverpalacearchive.com/ (English Motive effects of all five refinement levels, read
for comparison only):
  - /motives (to read the build id), /motives/_payload.json?<build> (the list: slug and id of
    every Motive), /motives/<slug>/_payload.json?<build> per Motive (72)
    -> cache/gametext/archive/motives/<slug>.payload.json, and their Motives by id in
    cache/gametext/archive/motives.json
And silverpalacearchive.com's robots.txt -> cache/gametext/archive/robots.txt.

robots.txt: raw.githubusercontent.com has none (404, read 2026-12-25); silverpalacearchive.com,
read 2026-12-15: `User-Agent: *` / `Disallow:` (empty); no Content-Signal.
Only the named files above are fetched (no crawling), one at a time, at least 1.2 s apart, with a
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
RAW = 'https://raw.githubusercontent.com/{repo}/{commit}/{file}'
ARCHIVE = 'https://silverpalacearchive.com'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
REFRESH = '--refresh' in sys.argv
GAP = 1.2
_last = [0.0]
count = {'sp': 0, 'archive': 0}
PIN = json.loads((ROOT / 'records' / 'pins.json').read_text())['sp']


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
    """The pinned SilverPalaceWiki files; each must parse as JSON, and version.json name the pinned version."""
    folder = OUT / 'sp' / PIN['commit']
    for f in PIN['files']:
        path = folder / f
        fetch('sp', RAW.format(repo=PIN['repo'], commit=PIN['commit'], file=f"{PIN['path']}/{f}"), path)
        try:
            json.loads(path.read_bytes())
        except ValueError as e:
            path.unlink()
            sys.exit(f'sp: {f} at {PIN["commit"][:10]} is not JSON ({e}); removed, run again')
    v = fetch('sp', RAW.format(repo=PIN['repo'], commit=PIN['commit'], file='wiki/public/version.json'), folder / 'version.json')
    if json.loads(v).get('version') != PIN['gameVersion']:
        sys.exit(f"sp: wiki/public/version.json at {PIN['commit'][:10]} says {json.loads(v).get('version')}, "
                 f"records/pins.json sp.gameVersion {PIN['gameVersion']}")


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
    print(f"fetched {count['sp']} files from {PIN['repo']} at {PIN['commit'][:10]} and {count['archive']} from "
          f"silverpalacearchive.com (the rest already in cache/gametext/)")


if __name__ == '__main__':
    main()
