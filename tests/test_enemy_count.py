"""Check enemy counts in the generated summaries and hand-written Systems indexes."""
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'pipeline'))
from build_systems import DIRS, DOCS, ROOT, enemies  # noqa: E402


class EnemyCount(unittest.TestCase):
    record = json.loads((ROOT / 'records/enemies.json').read_text())

    def check_count(self, text, prefix, expected):
        line = next((s for s in text.splitlines() if prefix in s), '')
        self.assertIn(prefix, line)
        self.assertRegex(line.split(prefix, 1)[1], rf'^\D*{expected}\D')

    def test_shared_name_and_missing_stats(self):
        # Three Gang Muscle IDs from the 1.0.0.41 pin. Only two have base stats.
        name = {lang: 'Gang Muscle' for lang in DIRS}
        roster = [{'id': i, 'name': name, 'base': [279, 33, 200]} for i in (4, 30001)]
        roster.append({'id': 30002, 'name': name, 'base': [None, None, None]})
        for lang in DIRS:
            with self.subTest(lang=lang):
                page = enemies(self.record | {'roster': roster}, lang, 'HP | ATK | DEF')
                self.check_count(page, 'description: ', 2)
                self.assertIn('| 30002 | — | — | — |', page)

    def test_published_counts(self):
        count = sum(None not in r['base'] for r in self.record['roster'])
        for directory in DIRS.values():
            systems = DOCS / directory / 'systems'
            for filename, prefix in [('enemies.md', 'description: '), ('index.md', '/systems/enemies/) | ')]:
                with self.subTest(path=systems / filename):
                    text = (systems / filename).read_text()
                    self.check_count(text, prefix, count)


if __name__ == '__main__':
    unittest.main()
