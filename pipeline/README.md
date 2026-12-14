# Pipeline

The character and version pages, `src/sidebar.json` and the character art are written from records. Run in this order; each script's docstring says what it reads and writes.

```
python3 -I pipeline/fetch_official.py [--refresh]   # notices, text table, art, pinned game data -> cache/
python3 -I pipeline/build_records.py                # -> records/characters.json
python3 -I pipeline/build_pages.py                  # -> characters/ in every language, public/art/characters/
python3 -I pipeline/build_versions.py               # -> versions/ in every language
python3 -I pipeline/check_prose.py                  # wording kept out of the visible text
```

Hand-kept records: `records/pins.json` (the game data commit), `records/notices.json` (each notice's id per language), `records/banners.json`, `records/versions.json`, `records/terms.json` (element names per language). The home pages are hand-written. `cache/` is not committed.
