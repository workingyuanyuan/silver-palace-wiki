"""Fetch the sources the records are built from into cache/ (not committed).

Usage: python3 -I pipeline/fetch_official.py [--refresh] [--lab]   (--lab: the pinned game data only)

Reads, from the global official site (robots.txt allows every path; SOURCES.md):
  - the notice list and every notice in five languages: cache/news/<lang>/list.json and
    cache/news/<lang>/<id>.json (`/server/index.php/home/news_list` and `news_detail`);
  - the site's text table in five languages, which holds the character roster
    (`characters.<n>.name|career|quote|des`): cache/ui/<lang>.json;
  - the full-figure character art of the roles page (`char_2d_img_<n>.<hash>.png`, the
    portrait-format file of each pair): cache/art/<n>.png, with cache/art/index.json naming
    the file each one came from.
And, from GitHub, the data files of `AmicBeam/silver_palace_lab` at the commit in
records/pins.json: cache/lab/<file> (the files the pin lists, release-talents.json included: the
progression data of the character pages and the Systems pages character-progression and
upgrade-materials, pipeline/build_progression.py).

Files already in cache/ are kept unless --refresh is given.
"""
import json
import pathlib
import re
import subprocess
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / 'cache'
SITE = 'https://silverpalace.elementagames.com'
UI = 'https://s.elementagames.com/uploads/activity_text/83abc9c8a39261d6eb9e15a27a401630/prod/{lang}/latest.json'
LANGS = ['en-us', 'zh-tw', 'zh-cn', 'ja-jp', 'ko-kr']
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
REFRESH = '--refresh' in sys.argv
LAB_ONLY = '--lab' in sys.argv


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def fetch_news():
    for lang in LANGS:
        items, page = [], 1
        while True:
            d = json.loads(get(f'{SITE}/server/index.php/home/news_list?lang={lang}&page={page}'))
            batch = d['data']['list']
            if not batch:
                break
            items += batch
            page += 1
        save(CACHE / 'news' / lang / 'list.json', json.dumps(items, ensure_ascii=False, indent=1).encode())
        for n in items:
            p = CACHE / 'news' / lang / f"{n['id']}.json"
            if REFRESH or not p.exists():
                save(p, get(f"{SITE}/server/index.php/home/news_detail?lang={lang}&id={n['id']}"))
        print(f'news {lang}: {len(items)} notices')


def fetch_ui():
    for lang in LANGS:
        p = CACHE / 'ui' / f'{lang}.json'
        if REFRESH or not p.exists():
            save(p, get(UI.format(lang=lang)))
    print('ui: 5 languages')


def fetch_art():
    """The roles page's chunk names each image `char_2d_img_<n>.<hash>.png`, two files per <n>
    (landscape for wide screens, portrait for phones). The portrait one shows the whole figure."""
    # The page lazy-loads the chunk that names the images: walk the chunks the entry names.
    html = get(f'{SITE}/zh-tw/roles').decode()
    todo = [m.split('/')[-1] for m in re.findall(r'/_nuxt/[A-Za-z0-9_.-]+\.js', html)]
    seen, names = set(), set()
    while todo:
        js = todo.pop()
        if js in seen or len(seen) > 300:
            continue
        seen.add(js)
        try:
            text = get(f'{SITE}/_nuxt/{js}').decode('utf-8', 'replace')
        except Exception:
            continue
        names |= set(re.findall(r'char_2d_img_\d+\.[A-Za-z0-9_-]+\.png', text))
        todo += [j for j in re.findall(r'(?<![A-Za-z0-9_.-])([A-Za-z0-9_-]{6,}(?:\.[A-Za-z0-9_-]+)?\.js)', text) if j not in seen]
    index = {}
    for name in sorted(names):
        n = int(name.split('_')[3].split('.')[0])
        raw = CACHE / 'art' / 'raw' / name
        if REFRESH or not raw.exists():
            save(raw, get(f'{SITE}/_nuxt/{name}'))
        w, h = (int(x) for x in subprocess.run(['identify', '-format', '%w %h', str(raw)], capture_output=True, text=True).stdout.split())
        if h > w:
            index[n] = {'file': name, 'url': f'{SITE}/_nuxt/{name}', 'width': w, 'height': h}
    save(CACHE / 'art' / 'index.json', json.dumps(index, indent=1, sort_keys=True).encode())
    print(f'art: {len(index)} portrait images of {len(names)} files')


def fetch_lab():
    pins = json.loads((ROOT / 'records' / 'pins.json').read_text())['lab']
    for f in pins['files']:
        p = CACHE / 'lab' / f
        if REFRESH or not p.exists():
            save(p, get(f"https://raw.githubusercontent.com/{pins['repo']}/{pins['commit']}/{pins['path']}/{f}"))
    print(f"lab: {len(pins['files'])} files at {pins['commit'][:10]}")


if __name__ == '__main__':
    if not LAB_ONLY:
        fetch_news()
        fetch_ui()
        fetch_art()
    fetch_lab()
