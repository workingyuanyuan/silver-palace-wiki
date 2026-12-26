// The Challenges and Gifts pages, the Gifting Guide of each character page, the Reactor rules on
// systems/catalysts, the Implement slots on systems/gear-sets and the access-path column of
// systems/upgrade-materials equal the records pipeline/build_wikidata.py writes
// (records/challenges.json, records/acquaintances.json, records/systems.json), so that a hand edit
// of a generated page or a template bug fails `pnpm verify` (run from scripts/check-dist.mjs).
// Every language is compared with the one record.
//
// A row is found by its first cell (a client name in 「」) and compared cell by cell, footnote marks
// and Markdown escapes removed; each page must also cite the pinned WikiOutput files it rests on.
//
//   node scripts/check-systems.mjs     # alone; exit 1 on a difference

import { existsSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const ROOT = new URL('../', import.meta.url);
const LANGS = [
	['', 'en'],
	['zh-tw/', 'zh-TW'],
	['zh-cn/', 'zh-CN'],
	['ja/', 'ja'],
	['ko/', 'ko'],
];
const json = (rel) => JSON.parse(readFileSync(new URL(rel, ROOT), 'utf8'));
const unesc = (s) => s.replace(/\\([!-/:-@[-`{-~])/g, '$1');
const plain = (c) => unesc(c.replace(/(\[\^\d+\])+/g, '').trim());
const fmt = (n) => n.toLocaleString('en-US');
const blob = (rec, file) => `https://github.com/${rec.repo}/blob/${rec.commit}/${rec.path}/${file}`;

function page(dir, slug) {
	const f = new URL(`src/content/docs/${dir}${slug}.md`, ROOT);
	if (!existsSync(f)) return null;
	const text = readFileSync(f, 'utf8');
	const m = /^---\n([\s\S]*?)\n---\n/.exec(text);
	const sources = [...(m ? m[1] : '').matchAll(/^\s+url: (\S+)/gm)].map((u) => u[1]);
	const rows = new Map();
	for (const line of (m ? text.slice(m[0].length) : text).split('\n')) {
		if (!line.startsWith('| ') || line.startsWith('| ---')) continue;
		const cells = line.slice(2, -2).split(' | ').map(plain);
		if (!rows.has(cells[0])) rows.set(cells[0], []);
		rows.get(cells[0]).push(cells);
	}
	return { sources, rows, text };
}

const linkNames = (cell) => [...cell.matchAll(/\[([^\]]+)\]\(([^)]+)\)/g)].map((m) => m[2]);

function checkEnemies(fail, dir, lang, ch, challenge, data) {
	const path = dir + 'systems/enemies.md';
	const challengePath = dir + 'systems/challenges.md';
	const enemies = page(dir + 'systems/', 'enemies');
	if (!enemies) return fail(path + ': missing');
	if (!challenge) return; // The caller reports a missing Challenges page.
	for (const file of [data.file, ch.file]) {
		for (const [p, sourcePath] of [[enemies, path], [challenge, challengePath]]) {
			if (!p.sources.includes(blob(data, file))) fail(sourcePath + ': missing source ' + file);
		}
	}
	const labels = json('records/progression.json').labels;
	const statsHeader = ['hp', 'atk', 'def'].map((k) => labels[k][lang]);
	const suffix = ' | ' + statsHeader.join(' | ') + ' |';
	const groups = ch.tabs.flatMap((t) => t.groups);
	const sections = challenge.text.split(/^### /m).slice(1);
	if (sections.length !== groups.length) fail(challengePath + ': wrong Challenge group count');
	for (const [i, g] of groups.entries()) {
		const lines = (sections[i] ?? '').split('\n');
		if (unesc(lines[0]) !== g.name[lang] || !lines.some((s) => s.includes(' | ID | ') && s.endsWith(suffix)))
			fail(challengePath + ': missing or mislabeled stats for ' + g.name[lang]);
		const changes = data.scales[g.id].flatMap((bp, j) =>
			bp && bp !== 10000 ? [statsHeader[j] + ' ×' + bp / 10000] : []);
		const notes = lines.filter((s) => !s.startsWith('|') && s.includes(' ×')).map(plain);
		const expected = changes.join(['en', 'ko'].includes(lang) ? ', ' : '、');
		if (notes.length !== Number(Boolean(expected)) || (expected && !notes[0].endsWith(' · ' + expected)))
			fail(challengePath + ': incorrect multiplier for ' + g.name[lang]);
	}
	if (enemies.text.split('\n').filter((s) => s.endsWith(suffix)).length !== 2)
		fail(path + ': mislabeled base stats or growth');
	const unknown = '—';
	const stats = (values) => values.map((n) => n === null ? unknown : fmt(n));
	const names = new Map(data.roster.map((r) => [r.id, r.name[lang]]));
	const compare = (pagePath, label, actual, expected) => {
		if (actual.length !== expected.length) fail(pagePath + ': wrong row count for ' + label);
		expected.forEach((row, i) => {
			if (JSON.stringify(row) !== JSON.stringify(actual[i])) fail(pagePath + ': expected ' + label + ' row ' + row.join(' | '));
		});
	};
	const rows = [...enemies.rows.values()].flat();
	// Names can repeat. Match by ID, including the 13 templates with no stats.
	const bases = rows.filter((r) => r.length === 5 && /^\d+$/.test(r[1]));
	const byId = new Map(bases.map((r) => [r[1], r]));
	if (bases.length !== data.roster.length) fail(path + ': wrong base stat count');
	compare(path, 'base', data.roster.map((r) => byId.get(String(r.id))),
		data.roster.map((r) => [r.name[lang], String(r.id), ...stats(r.base)]));
	compare(path, 'growth', rows.filter((r) => /^\d+$/.test(r[0]) && r.length === 4),
		Object.entries(data.growth).map(([lv, bp]) => [lv, ...bp.map((n) => '×' + (n / 10000).toFixed(4))]));
	const stages = ch.tabs.flatMap((t) => t.groups.flatMap((g) => g.stages));
	for (const stage of stages) {
		const key = `「${stage.name[lang]}」`;
		compare(challengePath, key, (challenge.rows.get(key) ?? []).slice(1), data.stages[stage.id].map((r) =>
			[key, names.get(r.id), String(r.id), r.level === null ? unknown : String(r.level), ...stats(r.stats)]));
	}
}

export function checkSystems(fail) {
	const data = json('records/enemies.json');
	const pin = json('records/pins.json').sp;
	if (data.commit !== pin.commit || data.gameVersion !== pin.gameVersion || !pin.files.includes(data.file))
		fail('records/enemies.json: stale sp pin');
	const ch = json('records/challenges.json');
	const ac = json('records/acquaintances.json');
	const chars = new Set(json('records/characters.json').map((c) => c.slug));
	for (const [dir, lang] of LANGS) {
		// Challenges: every stage row (name, Crisis Level, recommended level, enemy level, rewards).
		const c = page(`${dir}systems/`, 'challenges');
		checkEnemies(fail, dir, lang, ch, c, data);
		if (!c) {
			fail(`${dir}systems/challenges.md: missing`);
		} else {
			for (const file of [ch.file, 'items.json']) {
				if (!c.sources.includes(blob(ch, file))) fail(`${dir}systems/challenges.md: does not cite ${file}`);
			}
			for (const tab of ch.tabs) {
				for (const g of tab.groups) {
					for (const s of g.stages) {
						const key = `「${s.name[lang]}」`;
						const row = c.rows.get(key)?.[0];
						if (!row) {
							fail(`${dir}systems/challenges.md: no row for ${key}`);
							continue;
						}
						const want = s.rewards.map((r) => `「${ch.items[r.item][lang]}」` + ('count' in r ? (lang === 'ja' ? '' : ' ') + `×${fmt(r.count)}` : ''));
						const got = [String(s.crisis), String(s.recommendedLevel), String(s.enemyLevel)];
						if (row.slice(1, 4).join('|') !== got.join('|')) fail(`${dir}systems/challenges.md ${key}: ${row.slice(1, 4)} instead of ${got}`);
						for (const w of want) if (!row[4].includes(w)) fail(`${dir}systems/challenges.md ${key}: reward ${w} missing`);
						if (row[4].split('「').length - 1 !== want.length) fail(`${dir}systems/challenges.md ${key}: ${row[4].split('「').length - 1} rewards instead of ${want.length}`);
					}
				}
			}
		}
		// Gifts: every gift row (Trust and the characters linked).
		const gp = page(`${dir}systems/`, 'gifts');
		if (!gp) {
			fail(`${dir}systems/gifts.md: missing`);
		} else {
			for (const file of [ac.file, 'items.json']) {
				if (!gp.sources.includes(blob(ac, file))) fail(`${dir}systems/gifts.md: does not cite ${file}`);
			}
			for (const g of ac.gifts) {
				const key = `「${g.name[lang]}」`;
				const row = gp.rows.get(key)?.[0];
				if (!row) {
					fail(`${dir}systems/gifts.md: no row for ${key}`);
					continue;
				}
				if (row[2] !== fmt(g.trust)) fail(`${dir}systems/gifts.md ${key}: Trust ${row[2]} instead of ${fmt(g.trust)}`);
				const slugs = g.kind === 'exclusive' ? g.only : g.preferred;
				const got = linkNames(row.at(-1)).map((u) => u.replace(/\/$/, '').split('/').at(-1));
				if (got.join(',') !== slugs.join(',')) fail(`${dir}systems/gifts.md ${key}: characters ${got} instead of ${slugs}`);
				if (g.kind === 'regular' && row[3] !== fmt(g.preferredTrust)) fail(`${dir}systems/gifts.md ${key}: preferred Trust ${row[3]}`);
			}
		}
		// systems/catalysts: the Reactor Power of each catalyst and the cap per Crisis Level;
		// systems/gear-sets: each Implement slot's main stat; systems/upgrade-materials: each material's
		// access paths, the cell before the characters.
		const sys = json('records/systems.json');
		const cat = page(`${dir}systems/`, 'catalysts');
		if (cat) {
			const sep = lang === 'zh-TW' || lang === 'zh-CN' || lang === 'ja' ? '、' : ', ';
			const r = sys.reactor;
			if (!cat.text.includes(`| ${r.slotCosts.join(sep)} |`)) fail(`${dir}systems/catalysts.md: Reactor Power ${r.slotCosts.join(sep)} missing`);
			if (!cat.text.includes(`| ${r.perCharacter} |`)) fail(`${dir}systems/catalysts.md: catalysts per character missing`);
			for (const c of r.powerCaps) if (!cat.rows.get(String(c.crisis))?.some((row) => row[1] === String(c.power))) fail(`${dir}systems/catalysts.md: Crisis Level ${c.crisis} cap ${c.power} missing`);
			if (!cat.sources.includes(blob(sys, r.file))) fail(`${dir}systems/catalysts.md: does not cite ${r.file}`);
		}
		const gs = page(`${dir}systems/`, 'gear-sets');
		if (gs) {
			for (const slot of sys.implements.slots) {
				const row = gs.rows.get(slot.name[lang])?.[0];
				if (row?.[1] !== slot.mainName[lang]) fail(`${dir}systems/gear-sets.md: slot ${slot.name[lang]} main stat ${row?.[1]} instead of ${slot.mainName[lang]}`);
			}
			if (!gs.sources.includes(blob(sys, sys.implements.file))) fail(`${dir}systems/gear-sets.md: does not cite ${sys.implements.file}`);
		}
		const um = page(`${dir}systems/`, 'upgrade-materials');
		if (um) {
			const mats = json('records/progression.json').materials;
			const sep = lang === 'en' || lang === 'ko' ? ', ' : '、';
			for (const [id, paths] of Object.entries(sys.materialSources.materials)) {
				const key = `「${mats[id].name[lang]}」`;
				const row = um.rows.get(key)?.[0];
				const want = paths.map((x) => `「${x[lang]}」`).join(sep);
				if (row?.at(-2) !== want) fail(`${dir}systems/upgrade-materials.md ${key}: access paths ${row?.at(-2)} instead of ${want}`);
			}
		}
		// Each character page: the gifts it is preferred or exclusive for, and nothing else.
		for (const slug of chars) {
			const p = page(`${dir}characters/`, slug);
			if (!p) continue;
			for (const g of ac.gifts) {
				const key = `「${g.name[lang]}」`;
				const want = g.preferred.includes(slug) || g.only.includes(slug);
				const row = p.rows.get(key)?.[0];
				if (want && !row) fail(`${dir}characters/${slug}.md: no Gifting Guide row for ${key}`);
				if (!want && row) fail(`${dir}characters/${slug}.md: ${key} is not a gift ${slug} prefers`);
				if (row) {
					const trust = g.kind === 'exclusive' ? g.trust : g.preferredTrust;
					if (!row.includes(fmt(trust))) fail(`${dir}characters/${slug}.md ${key}: Trust ${fmt(trust)} missing`);
				}
			}
		}
	}
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
	let n = 0;
	checkSystems((m) => {
		n++;
		console.error(m);
	});
	if (n) process.exit(1);
	console.log('check-systems: pages equal the records');
}
