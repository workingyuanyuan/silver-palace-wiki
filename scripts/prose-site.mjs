// Site settings for scripts/prose-review.mjs (the prose ledger).
//
// - derived: locales a script writes from another. None: every language is written from the
//   official edition in that language.
// - skip(path, lang): text a page shows as the game gives it (records/characters.json,
//   records/banners.json): names, occupations, epithets, quotes, introductions and banner names
//   are the game's, not the site's prose.

import { readFileSync } from 'node:fs';

const cache = new Map();
const json = (rel) => {
	if (!cache.has(rel)) cache.set(rel, JSON.parse(readFileSync(new URL(`../${rel}`, import.meta.url), 'utf8')));
	return cache.get(rel);
};
const KEY = { '': 'en', 'zh-tw': 'zh-TW', 'zh-cn': 'zh-CN', ja: 'ja', ko: 'ko' };
const lines = (texts) => texts.flatMap((t) => (t || '').split('\n')).map((t) => t.trim()).filter(Boolean);

export default {
	derived: [],
	skip(path, lang) {
		const prefix = /^(zh-tw|zh-cn|ja|ko)\//.exec(path)?.[1] || '';
		const key = KEY[lang] || KEY[prefix] || 'en';
		const bare = path.replace(/^(zh-tw|zh-cn|ja|ko)\//, '');
		const chars = json('records/characters.json');
		const names = (c) => [c.name[key], c.title[key], ...c.forms.map((f) => f.epithet[key])];
		if (bare === 'characters/') return lines(chars.flatMap(names));
		const one = /^characters\/([a-z0-9-]+)\/$/.exec(bare);
		if (one) {
			const c = chars.find((x) => x.slug === one[1]);
			return c ? lines([...names(c), c.quote[key], c.intro[key]]) : [];
		}
		if (/^versions\//.test(bare)) {
			const b = json('records/banners.json');
			const texts = [b.standard[key]];
			for (const x of b.characters) texts.push(x.name[key], x.kind[key]);
			for (const x of b.motives) texts.push(x.name[key], x.kind[key], x.limited[key], ...x.rateUp[key], x.standard[key]);
			return lines([...texts, ...chars.map((c) => c.name[key])]);
		}
		return [];
	},
};
