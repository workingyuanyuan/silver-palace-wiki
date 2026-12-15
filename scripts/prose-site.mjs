// Site settings for scripts/prose-review.mjs (the prose ledger).
//
// - derived: locales a script writes from another: the Simplified Chinese community pages, whose
//   sentences pipeline/build_community.py converts from Traditional Chinese (OpenCC). Every other
//   page of every language is written from the official edition in that language.
// - skip(path, lang): text a page shows as the game gives it (records/characters.json,
//   records/banners.json): names, occupations, epithets, quotes, introductions and banner names
//   are the game's, not the site's prose. On community pages also the names of Motives, gear sets
//   and catalysts (records/community-terms.json, records/community-names.json, records/gametext.json), and what the guides
//   give as written: creators, video titles, conditions and tier names (records/community/sources.json).
//   On a character page and on systems/motives, systems/gear-sets and systems/catalysts also the game
//   text of records/gametext.json: profession, skill, 本性, Motive, passive, gear set and catalyst
//   names and texts, each line and each text joined on one line as a table cell shows it.
//   On a character page and on systems/character-progression and systems/upgrade-materials also the
//   client's names of records/progression.json: stats, 盎司, materials (and their other-language
//   names) and classes.

import { readFileSync, existsSync } from 'node:fs';

const cache = new Map();
const json = (rel) => {
	if (!cache.has(rel)) cache.set(rel, JSON.parse(readFileSync(new URL(`../${rel}`, import.meta.url), 'utf8')));
	return cache.get(rel);
};
const KEY = { '': 'en', 'zh-tw': 'zh-TW', 'zh-cn': 'zh-CN', ja: 'ja', ko: 'ko' };
const lines = (texts) => texts.flatMap((t) => (t || '').split('\n')).map((t) => t.trim()).filter(Boolean);
/** A game text in every form a page shows it: whole, each line, and joined on one line. */
const forms = (t) => (t ? [t, ...t.split('\n'), t.split('\n').filter((x) => x.trim()).join(' ')] : []);
/** The game text of records/gametext.json that a page shows (pipeline/build_gametext.py page_texts). */
function gametext(bare, key) {
	if (!existsSync(new URL('../records/gametext.json', import.meta.url))) return [];
	const g = json('records/gametext.json');
	const out = [];
	const add = (t) => out.push(...forms(t[key]));
	const one = /^characters\/([a-z0-9-]+)\/$/.exec(bare);
	if (one && g.characters[one[1]]) {
		const c = g.characters[one[1]];
		add(g.professions[c.profession]);
		for (const s of c.skills) add(s.name), add(s.text);
		for (const f of c.forms) for (const d of f.dupes) add(d.name), add(d.text);
	} else if (bare === 'systems/motives/') {
		for (const m of g.motives) {
			add(m.name), add(m.passive), add(g.professions[m.profession]);
			for (const r of m.refine) add(r);
		}
	} else if (bare === 'systems/gear-sets/') for (const x of g.suits) add(x.name), add(x.effect);
	else if (bare === 'systems/catalysts/') for (const x of g.catalysts) add(x.name), add(x.effect);
	return out;
}

/** The client's names of records/progression.json that a page shows (pipeline/build_pages.py, build_items.py). */
function progression(bare, key) {
	if (!existsSync(new URL('../records/progression.json', import.meta.url))) return [];
	const p = json('records/progression.json');
	const g = existsSync(new URL('../records/gametext.json', import.meta.url)) ? json('records/gametext.json') : { professions: {} };
	const out = [];
	if (/^characters\/[a-z0-9-]+\/$/.test(bare) || bare === 'systems/character-progression/') {
		for (const x of [...Object.values(p.labels), ...Object.values(p.talentStats)]) out.push(x[key]);
		for (const m of Object.values(p.materials)) out.push(m.name[key]);
		if (bare === 'systems/character-progression/') for (const x of Object.values(g.professions)) out.push(x[key]);
	} else if (bare === 'systems/upgrade-materials/') {
		for (const m of Object.values(p.materials)) out.push(...Object.values(m.name));
		for (const x of Object.values(g.professions)) out.push(x[key]);
	}
	return out.filter(Boolean);
}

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
			if (existsSync(new URL('../records/gametext.json', import.meta.url))) {
				const g = json('records/gametext.json');
				for (const x of [...g.motives, ...g.suits, ...g.catalysts]) texts.push(x.name[key]);
			}
			if (existsSync(new URL('../records/community/sources.json', import.meta.url))) {
				for (const s of json('records/community/sources.json').sources) texts.push(s.creator, s.title, s.conditions, ...(s.scale || []));
			}
			return lines(texts);
		}
		const one = /^characters\/([a-z0-9-]+)\/$/.exec(bare);
		if (one) {
			const c = chars.find((x) => x.slug === one[1]);
			return c ? [...lines([...names(c), c.quote[key], c.intro[key]]), ...gametext(bare, key).map((t) => t.trim()).filter(Boolean), ...progression(bare, key)] : [];
		}
		if (/^systems\/(motives|gear-sets|catalysts)\/$/.test(bare)) return gametext(bare, key).map((t) => t.trim()).filter(Boolean);
		if (/^systems\/(character-progression|upgrade-materials)\/$/.test(bare)) return progression(bare, key);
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
