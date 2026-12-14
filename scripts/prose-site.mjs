// Site settings for scripts/prose-review.mjs (the prose ledger).
//
// - derived: locales a script writes from another: the Simplified Chinese community pages, whose
//   sentences pipeline/build_community.py converts from Traditional Chinese (OpenCC). Every other
//   page of every language is written from the official edition in that language.
// - skip(path, lang): text a page shows as the game gives it (records/characters.json,
//   records/banners.json): names, occupations, epithets, quotes, introductions and banner names
//   are the game's, not the site's prose. On community pages also the names of Motives, gear sets
//   and catalysts (records/community-terms.json, records/community-names.json), and what the guides
//   give as written: creators, video titles, conditions and tier names (records/community/sources.json).

import { readFileSync, existsSync } from 'node:fs';

const cache = new Map();
const json = (rel) => {
	if (!cache.has(rel)) cache.set(rel, JSON.parse(readFileSync(new URL(`../${rel}`, import.meta.url), 'utf8')));
	return cache.get(rel);
};
const KEY = { '': 'en', 'zh-tw': 'zh-TW', 'zh-cn': 'zh-CN', ja: 'ja', ko: 'ko' };
const lines = (texts) => texts.flatMap((t) => (t || '').split('\n')).map((t) => t.trim()).filter(Boolean);

export default {
	derived: ['zh-cn/community'],
	skip(path, lang) {
		const prefix = /^(zh-tw|zh-cn|ja|ko)\//.exec(path)?.[1] || '';
		const key = KEY[lang] || KEY[prefix] || 'en';
		const bare = path.replace(/^(zh-tw|zh-cn|ja|ko)\//, '');
		const chars = json('records/characters.json');
		const names = (c) => [c.name[key], c.title[key], ...c.forms.map((f) => f.epithet[key])];
		if (bare === 'characters/') return lines(chars.flatMap(names));
		if (/^community\//.test(bare)) {
			const texts = chars.flatMap(names);
			const terms = existsSync(new URL('../records/community-terms.json', import.meta.url)) ? json('records/community-terms.json') : {};
			for (const group of ['motives', 'suits', 'catalysts']) {
				for (const [name, r] of Object.entries(terms[group] || {})) texts.push(name, r['zh-TW']);
			}
			const hand = json('records/community-names.json');
			for (const r of Object.values(hand.motives)) texts.push(r[key]);
			if (existsSync(new URL('../records/community/sources.json', import.meta.url))) {
				for (const s of json('records/community/sources.json').sources) texts.push(s.creator, s.title, s.conditions, ...(s.scale || []));
			}
			return lines(texts);
		}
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
