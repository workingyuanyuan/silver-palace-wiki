// Game text on the pages equals records/gametext.json (pipeline/build_gametext.py), so that a hand
// edit of a generated page or a template bug fails `pnpm verify` (run from scripts/check-dist.mjs).
//
// Reads the Markdown sources in src/content/docs/ of every language: each character page (its Class
// row, the names of its skills table, each skill's block quote with the passive skill's, the rows of
// its 本性 table) and
// systems/motives, systems/gear-sets and systems/catalysts (every name, passive, profession and
// effect, in the order the pipeline writes them). Every text in 「」 or a block quote must equal the
// record for the page's language, with Markdown escapes removed and line breaks of a table cell as
// spaces (pipeline/build_gametext.py inline and quoted). Also: a page's sources list the
// SilverPalaceWiki dataset files (github.com/mc-ctrl/SilverPalaceWiki) of its game text and, on a
// character page, of its stats and material names (records/progression.json), each once, and no other
// file of that repository or page of sp.csxylic.com or silverpalacearchive.com (the language parity
// check of check-dist.mjs leaves those sources out, since each language takes its game text from
// another edition: AGENTS.md, Decisions).
//
//   node scripts/check-gametext.mjs     # alone; exit 1 on a difference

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
// The h2 of the skills and 本性 sections and the Class row, as pipeline/build_pages.py writes them.
const SKILLS = { en: 'Skills', 'zh-TW': '技能組', 'zh-CN': '技能组', ja: 'スキル一覧', ko: '스킬 목록' };
const CLS = { en: 'Class', 'zh-TW': '身分', 'zh-CN': '身份', ja: 'クラス', ko: '클래스' };
const STARS = { en: '{r}★', 'zh-TW': '{r}★', 'zh-CN': '{r}★', ja: '★{r}', ko: '{r}성' }; // pipeline/build_items.py T stars
export const GAME_TEXT_SOURCE = /^https:\/\/(sp\.csxylic\.com\/|silverpalacearchive\.com\/|github\.com\/mc-ctrl\/SilverPalaceWiki\/)/;

const json = (rel) => JSON.parse(readFileSync(new URL(rel, ROOT), 'utf8'));
/** Markdown escapes removed: a backslash before ASCII punctuation. */
const unesc = (s) => s.replace(/\\([!-/:-@[-`{-~])/g, '$1');
/** A record text as a table cell shows it: its lines joined by spaces. */
const cell = (t) => t.split('\n').filter((x) => x.trim()).join(' ');
/** A record text as a block quote gives it back: blank lines between paragraphs. */
const para = (t) => t.replace(/\n\s*\n/g, '\n\n');

function parse(text) {
	const m = /^---\n([\s\S]*?)\n---\n/.exec(text);
	const front = m ? m[1] : '';
	const body = m ? text.slice(m[0].length) : text;
	const sources = [];
	const src = /^sources:\n((?:[ ]{2,}.*\n?)*)/m.exec(front);
	if (src) for (const u of src[1].matchAll(/^\s+url: (\S+)/gm)) sources.push(u[1]);
	return { body: body.split('\n'), sources };
}

/** The sections of a body under each heading of `level` (2: `## `), by heading text. */
function sections(lines, level) {
	const mark = '#'.repeat(level) + ' ';
	const out = [];
	let cur = null;
	for (const line of lines) {
		if (line.startsWith(mark)) out.push((cur = { head: line.slice(mark.length).trim(), lines: [] }));
		else if (/^#{1,6} /.test(line) && line.match(/^#+/)[0].length < level) cur = null;
		else if (cur) cur.lines.push(line);
	}
	return out;
}

/** The cells of a table row, footnote marks removed. */
const cells = (line) =>
	line
		.replace(/^\|\s?|\s?\|$/g, '')
		.split(/(?<!\\)\s\|\s/)
		.map((c) => c.trim().replace(/(\[\^\d+\])+$/, ''));
/** The text of a cell in 「」, unescaped; null when the cell is not quoted. */
const quoted = (c) => (c.startsWith('「') && c.endsWith('」') ? unesc(c.slice(1, -1)) : null);
const rows = (lines) => lines.filter((l) => l.startsWith('| ') && !/^\| ---/.test(l)).map(cells);

/** The block quotes of a section, each as text: hard breaks and `>` lines read back. */
function blockquotes(lines) {
	const out = [];
	let cur = null;
	for (const line of lines) {
		if (line.startsWith('>')) {
			(cur ??= []).push(line.replace(/^> ?/, ''));
		} else if (cur) {
			out.push(cur);
			cur = null;
		}
	}
	if (cur) out.push(cur);
	return out.map((q) => unesc(q.map((l) => l.replace(/\\$/, '')).join('\n')));
}

export function checkGametext(fail) {
	if (!existsSync(new URL('records/gametext.json', ROOT))) return;
	const g = json('records/gametext.json');
	const names = json('records/community-names.json');
	const formOf = Object.fromEntries(Object.entries(names.detective_forms).filter(([k]) => !k.startsWith('_')));
	const characters = json('records/characters.json');
	const terms = json('records/terms.json');
	const same = (page, what, got, want) => {
		if (JSON.stringify(got) !== JSON.stringify(want)) {
			// Of two lists, the first entry that differs.
			const k = Array.isArray(got) && Array.isArray(want) ? want.findIndex((w, i) => JSON.stringify(w) !== JSON.stringify(got[i])) : -1;
			if (k >= 0 && got.length === want.length) [got, want, what] = [got[k], want[k], `${what}, entry ${k + 1}`];
			const a = JSON.stringify(got ?? null).slice(0, 300);
			const b = JSON.stringify(want ?? null).slice(0, 300);
			fail(page, `game text differs from records/gametext.json (${what}):\n    page:   ${a}\n    record: ${b}`);
		}
	};
	const read = (dir, rel) => {
		const f = new URL(`src/content/docs/${dir}${rel}.md`, ROOT);
		return existsSync(f) ? parse(readFileSync(f, 'utf8')) : null;
	};
	const sourcesOf = (page, got, want) =>
		same(page, 'sources in mc-ctrl/SilverPalaceWiki, sp.csxylic.com and silverpalacearchive.com', got.filter((u) => GAME_TEXT_SOURCE.test(u)).sort(), [...new Set(want)].sort());

	for (const [dir, lang] of LANGS) {
		for (const rec of characters) {
			const c = g.characters[rec.slug];
			const page = `${dir}characters/${rec.slug}`;
			const p = read(dir, `characters/${rec.slug}`);
			if (!c || !p) {
				fail(page, c ? 'no page' : 'no record in records/gametext.json');
				continue;
			}
			const shown = c.forms.some((f) => JSON.stringify(f.dupes) !== JSON.stringify(c.forms[0].dupes)) ? c.forms : c.forms.slice(0, 1);
			const cls = p.body.find((l) => l.startsWith(`| ${CLS[lang]} | `));
			same(page, 'class', cls ? cells(cls)[1] : null, g.professions[c.profession][lang]);
			const h2 = sections(p.body, 2);
			const sk = h2.find((s) => s.head === SKILLS[lang]);
			same(page, 'skill names', sk ? rows(sk.lines).slice(1).map((r) => quoted(r[1])) : null, c.skills.map((s) => s.name[lang]));
			same(page, 'skill texts', sk ? blockquotes(sk.lines) : null, c.skills.map((s) => para(s.text[lang])));
			const du = h2.find((s) => s.head === '本性');
			const want = shown.flatMap((f) => f.dupes.map((d) => [String(d.level), d.name[lang], cell(d.text[lang])]));
			const got = du ? rows(du.lines).filter((r) => /^\d+$/.test(r[0])).map((r) => [r[0], quoted(r[1]), quoted(r[2])]) : null;
			same(page, '本性', got, want);
			// The dataset file of the game text, and (records/progression.json) those of the stats, talents and
			// material names; zh-CN takes its game text from the lab, and the rest from the same files.
			const P = existsSync(new URL('records/progression.json', ROOT)) ? json('records/progression.json') : null;
			const prog = P?.characters[rec.slug];
			const mats = prog ? Object.values(P.materials).filter((m) => m.characters.includes(rec.slug)).map((m) => m.sp) : [];
			sourcesOf(page, p.sources, [...shown.map((f) => c.sp[c.ids.indexOf(f.id)]), ...(prog ? [prog.sp, prog.spTalents] : []), ...mats]);
			if (shown.length > 1) {
				const heads = sections(du.lines, 3).map((s) => s.head);
				same(page, '本性 forms', heads, shown.map((f) => rec.forms[formOf[f.id]].epithet[lang]));
			}
		}

		// Motives: rarity 5, 4, 3, each by id, as pipeline/build_items.py writes them.
		{
			const page = `${dir}systems/motives`;
			const p = read(dir, 'systems/motives');
			if (!p) fail(page, 'no page');
			else {
				const order = [5, 4, 3].flatMap((r) => g.motives.filter((m) => m.rarity === r).sort((a, b) => a.id.localeCompare(b.id)));
				const h3 = sections(p.body, 3);
				same(page, 'Motive names', h3.map((s) => unesc(s.head)), order.map((m) => m.name[lang]));
				h3.forEach((s, i) => {
					const m = order[i];
					if (!m) return;
					const r = rows(s.lines);
					// A Deep Motive has two more rows after the class: its type and its highest refinement.
					const k = m.type ? 2 : 0;
					if (m.type) same(page, `${m.id} type and highest refinement`, [quoted(r[2]?.[1] ?? ''), r[3]?.[1]], [m.type[lang], String(m.refineCap)]);
					same(page, `${m.id} rarity, class and passive`, [r[0]?.[1], r[1]?.[1], quoted(r[2 + k]?.[1] ?? '')], [STARS[lang].replace('{r}', m.rarity), g.professions[m.profession][lang], m.passive[lang]]);
					same(page, `${m.id} refinements`, r.slice(4 + k).map((x) => [x[0], quoted(x[1])]), m.refine.map((t, k) => [String(k + 1), cell(t[lang])]));
				});
				// The class names on en, zh-TW, ja and ko are those of the file of g.professionsSp.
				sourcesOf(page, p.sources, lang === 'zh-CN' ? [] : [...g.motives.map((m) => m.sp), g.professionsSp]);
			}
		}
		for (const [slug, key] of [
			['gear-sets', 'suits'],
			['catalysts', 'catalysts'],
		]) {
			const page = `${dir}systems/${slug}`;
			const p = read(dir, `systems/${slug}`);
			if (!p) {
				fail(page, 'no page');
				continue;
			}
			// Gear sets by id; catalysts by element (records/terms.json order, 通用 last), then by id.
			const els = [...Object.keys(terms.element), ...Object.keys(terms.catalystElement).filter((k) => !k.startsWith('_'))];
			const rank = (x) => (key === 'catalysts' ? els.indexOf(x.element) * 1e9 : 0) + Number(x.id) % 1e9;
			const order = [...g[key]].sort((a, b) => rank(a) - rank(b));
			const got = rows(p.body).filter((r) => quoted(r[0]) !== null).map((r) => [quoted(r[0]), quoted(r[1])]);
			same(page, slug, got, order.map((x) => [x.name[lang], cell(x.effect[lang])]));
			// The Implement slots (gear-sets) and the Reactor rules (catalysts) cite their dataset file in every
			// language (records/systems.json, scripts/check-systems.mjs).
			const sys = json('records/systems.json');
			const extra = `https://github.com/${sys.repo}/blob/${sys.commit}/${sys.path}/${sys[slug === 'gear-sets' ? 'implements' : 'reactor'].file}`;
			sourcesOf(page, p.sources, [...(lang === 'zh-CN' ? [] : order.map((x) => x.sp)), extra]);
		}
	}
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
	const failures = [];
	checkGametext((page, message) => failures.push(`${page}: ${message}`));
	for (const f of failures) console.error('- ' + f);
	console.log(failures.length ? `FAIL: ${failures.length} game text problem(s)` : 'PASS: the game text on every page equals records/gametext.json');
	process.exit(failures.length ? 1 : 0);
}
