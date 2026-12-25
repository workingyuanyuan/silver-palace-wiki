// Progression data on the pages equals records/progression.json (pipeline/build_progression.py), so
// that a hand edit of a generated page or a template bug fails `pnpm verify` (run from
// scripts/check-dist.mjs). Every language is compared with the one record, so the numbers of the
// five languages are the same.
//
// Reads the Markdown sources in src/content/docs/ of every language:
//   - each character page: the Base stats tables (level, ascension, HP, ATK, DEF; a footnote mark on
//     exactly the computed pre-ascension rows; the six constant stats), the Talents table (node,
//     unlock level, stat, value, 盎司, materials) with the sentence that names a value the
//     SilverPalaceWiki data gives otherwise, the ascension table (each ascension's materials and 盎司, and the total) and
//     the skill materials; its sources include release-talents.json;
//   - systems/character-progression: the level-up, ascension, skill and talent tables, and the class
//     materials;
//   - systems/upgrade-materials: each material's name, other names and the characters linked.
// Names (materials, stats, 盎司, classes) are compared as the page writes them, Markdown escapes
// removed (pipeline/build_gametext.py inline).
//
//   node scripts/check-progression.mjs     # alone; exit 1 on a difference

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
// The headings pipeline/build_pages.py and pipeline/build_items.py write (their T and P).
const H = {
	en: { base: 'Base stats', talents: 'Talents', mats: 'Ascension and skill materials', asc: 'Ascension', skill: 'Skill level-up', levelup: 'Level-up', byClass: 'Materials by class', costs: 'Costs of each skill', mAsc: 'Ascension materials', mSkill: 'Skill and talent materials', total: 'Total' },
	'zh-TW': { base: '基礎數值', talents: '天賦', mats: '突破與技能材料', asc: '突破', skill: '技能升級', levelup: '升級', byClass: '各身分的材料', costs: '每個技能的消耗', mAsc: '突破材料', mSkill: '技能與天賦材料', total: '合計' },
	'zh-CN': { base: '基础数值', talents: '天赋', mats: '突破与技能材料', asc: '突破', skill: '技能升级', levelup: '升级', byClass: '各身份的材料', costs: '每个技能的消耗', mAsc: '突破材料', mSkill: '技能与天赋材料', total: '合计' },
	ja: { base: '基礎ステータス', talents: '天賦', mats: '突破・スキル素材', asc: '突破', skill: 'スキルレベルアップ', levelup: 'レベルアップ', byClass: 'クラス別の素材', costs: 'スキル1つあたりの消費', mAsc: '突破素材', mSkill: 'スキル・天賦素材', total: '合計' },
	ko: { base: '기본 능력치', talents: '특성', mats: '돌파 및 스킬 재료', asc: '돌파', skill: '스킬 레벨업', levelup: '레벨업', byClass: '클래스별 재료', costs: '스킬 하나의 소모량', mAsc: '돌파 재료', mSkill: '스킬·특성 재료', total: '합계' },
};
const SKILLS = { en: 'Skills', 'zh-TW': '技能組', 'zh-CN': '技能组', ja: 'スキル一覧', ko: '스킬 목록' }; // pipeline/build_pages.py T skills
const LAB_TALENTS = /\/release-talents\.json$/;
const SP = /^https:\/\/(sp\.csxylic\.com|github\.com\/mc-ctrl\/SilverPalaceWiki)\//; // the client data's sources (records/progression.json `sp`)
const SP_NAME = 'SilverPalaceWiki'; // how the differs sentence names the dataset (pipeline/build_pages.py T differs)
const SHARED = '11300000';

const json = (rel) => JSON.parse(readFileSync(new URL(rel, ROOT), 'utf8'));
const unesc = (s) => s.replace(/\\([!-/:-@[-`{-~])/g, '$1');
const MARK = /(\[\^\d+\])+/g;
const plain = (c) => unesc(c.replace(MARK, '').trim());
const num = (c) => Number(plain(c).replace(/,/g, ''));
const hasMark = (c) => /\[\^\d+\]/.test(c);

function parse(text) {
	const m = /^---\n([\s\S]*?)\n---\n/.exec(text);
	const front = m ? m[1] : '';
	const body = m ? text.slice(m[0].length) : text;
	const sources = [...front.matchAll(/^\s+url: (\S+)/gm)].map((u) => u[1]).filter((u, i, a) => a.indexOf(u) === i);
	return { body: body.split('\n'), sources };
}
/** Sections under each heading of `level`, by heading text, until a heading of that level or higher. */
function sections(lines, level) {
	const out = [];
	let cur = null;
	for (const line of lines) {
		const h = /^(#{1,6}) (.*)$/.exec(line);
		if (h && h[1].length === level) out.push((cur = { head: h[2].trim(), lines: [] }));
		else if (h && h[1].length < level) cur = null;
		else if (cur) cur.lines.push(line);
	}
	return out;
}
const cells = (line) =>
	line
		.replace(/^\|\s?|\s?\|$/g, '')
		.split(/(?<!\\)\s\|\s/)
		.map((c) => c.trim());
/** The tables of a section: each a list of rows (header row first), the separator left out. */
function tables(lines) {
	const out = [];
	let cur = null;
	for (const l of lines) {
		if (l.startsWith('| ')) {
			if (!/^\| ---/.test(l)) (cur ??= []).push(cells(l));
		} else if (cur) {
			out.push(cur);
			cur = null;
		}
	}
	if (cur) out.push(cur);
	return out;
}
/** 「name」 ×count items of a cell, as [name, count]. */
const items = (c) => [...c.matchAll(/「((?:[^」\\]|\\.)*)」(?:\[\^\d+\])*(?: ×([\d,]+))?/g)].map((m) => [unesc(m[1]), m[2] ? Number(m[2].replace(/,/g, '')) : null]);
const linkTargets = (c) => [...c.matchAll(/\]\(\/(?:[a-z-]+\/)?characters\/([a-z0-9-]+)\/\)/g)].map((m) => m[1]);

export function checkProgression(fail) {
	if (!existsSync(new URL('records/progression.json', ROOT))) return;
	const P = json('records/progression.json');
	const G = json('records/gametext.json');
	const recs = json('records/characters.json');
	const name = (i, lang) => P.materials[String(i)].name[lang];
	const same = (page, what, got, want) => {
		if (JSON.stringify(got) !== JSON.stringify(want)) {
			const k = Array.isArray(got) && Array.isArray(want) ? want.findIndex((w, i) => JSON.stringify(w) !== JSON.stringify(got[i])) : -1;
			if (k >= 0 && got.length === want.length) [got, want, what] = [got[k], want[k], `${what}, row ${k + 1}`];
			fail(page, `progression data differs from records/progression.json (${what}):\n    page:   ${JSON.stringify(got ?? null).slice(0, 300)}\n    record: ${JSON.stringify(want ?? null).slice(0, 300)}`);
		}
	};
	const read = (dir, rel) => {
		const f = new URL(`src/content/docs/${dir}${rel}.md`, ROOT);
		return existsSync(f) ? parse(readFileSync(f, 'utf8')) : null;
	};
	for (const [dir, lang] of LANGS) {
		const h = H[lang];
		const oz = P.labels.ounce[lang];
		for (const rec of recs) {
			const c = P.characters[rec.slug];
			const page = `${dir}characters/${rec.slug}`;
			const p = read(dir, `characters/${rec.slug}`);
			if (!c || !p) {
				fail(page, c ? 'no page' : 'no record in records/progression.json');
				continue;
			}
			const h2 = sections(p.body, 2);
			const sec = (head) => h2.find((s) => s.head === head);
			// The order of the sections (design review, 2026-12-15).
			// A character that prefers gifts ends with the Gifting Guide (records/acquaintances.json, scripts/check-systems.mjs).
			const guide = json('records/acquaintances.json').words.gifting_guide[lang];
			const order = h2.map((s) => s.head).filter((x, i, a) => !(x === guide && i === a.length - 1));
			const at = (x) => order.indexOf(x);
			if (!(at(h.base) > 0 && at(h.base) + 1 === at(SKILLS[lang]) && at(SKILLS[lang]) + 1 === at('本性') && at('本性') + 1 === at(h.talents) && at(h.talents) + 1 === at(h.mats) && at(h.mats) === order.length - 1))
				fail(page, `sections are not in the order Introduction, ${h.base}, ${SKILLS[lang]}, 本性, ${h.talents}, ${h.mats}: ${order.join(' | ')}`);
			// Base stats
			const [st, co] = tables(sec(h.base)?.lines ?? []);
			same(page, 'base stats', st ? st.slice(1).map((r) => [num(r[0]), num(r[1]), num(r[2]), num(r[3]), num(r[4]), hasMark(r[0])]) : null, c.stats);
			same(page, 'base stat labels', st ? st[0].slice(2).map(plain) : null, ['hp', 'atk', 'def'].map((k) => P.labels[k][lang]));
			same(page, 'constant stats', co ? co.slice(1).map((r) => [plain(r[0]), plain(r[1])]) : null, Object.entries(c.constants).map(([k, v]) => [P.labels[k][lang], v]));
			// Talents
			const cls = P.classes[c.class];
			const ids = { ...Object.fromEntries(cls.family.map((i, n) => [String(n + 1), i])), item: cls.item, shared: Number(SHARED) };
			const nodes = Object.fromEntries(P.talentNodes.map((x) => [x.node, x]));
			const ts = sec(h.talents);
			const [tt] = tables(ts?.lines ?? []);
			same(page, 'talents', tt ? tt.slice(1).map((r) => [num(r[0]), num(r[1]), plain(r[2]), plain(r[3]), num(r[4]), items(r[5])]) : null,
				c.talents.map((x) => [x.node, nodes[x.node].level, P.talentStats[x.stat][lang], x.value, nodes[x.node].ounce, Object.entries(nodes[x.node].counts).map(([k, n]) => [name(ids[k], lang), n])]));
			same(page, 'talents header', tt ? plain(tt[0][4]) : null, oz);
			const differs = [...new Set(c.talents.filter((x) => x.sp).map((x) => `${x.stat}|${x.sp}`))].map((k) => k.split('|'));
			const prose = (ts?.lines ?? []).filter((l) => l.trim() && !l.startsWith('|')).join('\n');
			for (const [stat, sp] of differs) {
				if (!prose.includes(SP_NAME) || !prose.includes(P.talentStats[stat][lang]) || !prose.includes(sp))
					fail(page, `the Talents section does not say that ${SP_NAME} gives ${stat} as ${sp}`);
			}
			if (!differs.length && prose.includes(SP_NAME)) fail(page, `the Talents section names ${SP_NAME}, but the record has no difference`);
			// Ascension and skill materials
			const ms = sections(sec(h.mats)?.lines ?? [], 3);
			const [at_] = tables(ms.find((s) => s.head === h.asc)?.lines ?? []);
			const a = c.ascension;
			const total = new Map();
			let totalOz = 0;
			const want = P.ascension.map((s) => {
				const row = [a.concentrate, a.second, a.third[s.third - 1]].map((i, n) => {
					total.set(i, (total.get(i) ?? 0) + s.counts[n]);
					return [name(i, lang), s.counts[n]];
				});
				totalOz += s.ounce;
				return [String(s.level), row, s.ounce];
			});
			want.push([h.total, [...total].map(([i, n]) => [name(i, lang), n]), totalOz]);
			same(page, 'ascension', at_ ? at_.slice(1).map((r) => [plain(r[0]), items(r[1]), num(r[2])]) : null, want);
			const [sk] = tables(ms.find((s) => s.head === h.skill)?.lines ?? []);
			same(page, 'skill materials', sk ? sk.slice(1).map((r) => items(r[1])[0]?.[0]) : null, [...cls.family, cls.item, SHARED].map((i) => name(i, lang)));
			if (!p.sources.some((u) => LAB_TALENTS.test(u))) fail(page, 'sources lack release-talents.json');
			if (!p.sources.includes(c.sp) || !p.sources.includes(c.spTalents)) fail(page, `sources lack ${c.sp} or ${c.spTalents}`);
		}

		// systems/character-progression
		{
			const page = `${dir}systems/character-progression`;
			const p = read(dir, 'systems/character-progression');
			if (!p) fail(page, 'no page');
			else {
				const h2 = sections(p.body, 2);
				const sec = (head) => h2.find((s) => s.head === head)?.lines ?? [];
				const [lv] = tables(sec(h.levelup));
				const dash = (c) => (plain(c) === '—' ? 0 : num(c));
				same(page, 'level-up', lv ? lv.slice(1, -1).map((r) => [num(r[0]), dash(r[1]), num(r[2]), dash(r[3])]) : null, P.exp);
				same(page, 'level-up total', lv ? [plain(lv.at(-1)[0]), num(lv.at(-1)[1]), num(lv.at(-1)[3])] : null, [h.total, P.expTotal, P.ounceTotal]);
				const [as] = tables(sec(h.asc));
				same(page, 'ascension', as ? as.slice(1, -1).map((r) => [num(r[0]), num(r[1]), num(r[2]), num(r[3]), num(r[4]), num(r[5]), Number(/^\d+/.exec(plain(r[6]))[0]), num(r[7])]) : null,
					P.ascension.map((s) => [s.tier, s.level, s.crisis, s.capAfter, ...s.counts, s.ounce]));
				const sub = sections(sec(h.skill), 3);
				const [bc] = tables(sub.find((s) => s.head === h.byClass)?.lines ?? []);
				same(page, 'materials by class', bc ? bc.slice(1).map((r) => [plain(r[0]), ...r.slice(1).map((x) => items(x)[0]?.[0])]) : null,
					Object.entries(P.classes).map(([k, x]) => [G.professions[k][lang], ...[...x.family, x.item, SHARED].map((i) => name(i, lang))]));
				const cols = ['1', '2', '3', '4', 'item', 'shared'];
				const cnt = (r, k) => (plain(r) === '—' ? 0 : num(r));
				const [cs] = tables(sub.find((s) => s.head === h.costs)?.lines ?? []);
				same(page, 'skill costs', cs ? cs.slice(1, 10).map((r) => [num(r[1]), num(r[2]), ...r.slice(3).map(cnt)]) : null,
					P.skill.map((s) => [s.ascension, s.ounce, ...cols.map((k) => s.counts[k] ?? 0)]));
				const pu = P.passiveUnlock;
				same(page, 'passive skill unlock', cs ? [num(cs[11][1]), num(cs[11][2]), ...cs[11].slice(3).map(cnt)] : null, [pu.ascension, pu.ounce, ...cols.map((k) => pu.counts[k] ?? 0)]);
				const talentsHead = h2.at(-1)?.head;
				const [tn] = tables(sec(talentsHead));
				same(page, 'talent nodes', tn ? tn.slice(1, -1).map((r) => [num(r[0]), num(r[1]), plain(r[2]) === '—' ? [] : plain(r[2]).split(/[,、]\s*/).map(Number), num(r[3]), ...r.slice(4).map(cnt)]) : null,
					P.talentNodes.map((x) => [x.node, x.level, x.requires, x.ounce, ...cols.slice(0, 5).map((k) => x.counts[k] ?? 0)]));
				if (!p.sources.some((u) => LAB_TALENTS.test(u))) fail(page, 'sources lack release-talents.json');
				const first = Object.values(P.characters)[0];
				const wantSp = [first.sp, ...new Set(Object.values(P.classes).flatMap((x) => [...x.family, x.item, SHARED].map((i) => P.materials[String(i)].sp)))];
				same(page, 'sources in mc-ctrl/SilverPalaceWiki', p.sources.filter((u) => SP.test(u)).sort(), [...new Set(wantSp)].sort());
			}
		}

		// systems/upgrade-materials
		{
			const page = `${dir}systems/upgrade-materials`;
			const p = read(dir, 'systems/upgrade-materials');
			if (!p) fail(page, 'no page');
			else {
				const rows = tables(p.body).flatMap((t) => t.slice(1));
				const got = rows.map((r) => [items(r[0])[0]?.[0], linkTargets(r.at(-1))]).sort((x, y) => String(x[0]).localeCompare(String(y[0])));
				const want = Object.values(P.materials).map((m) => [m.name[lang], m.characters]).sort((x, y) => x[0].localeCompare(y[0]));
				same(page, 'materials and their characters', got, want);
				for (const r of rows) {
					const m = Object.values(P.materials).find((x) => x.name[lang] === items(r[0])[0]?.[0]);
					if (!m) continue;
					const others = [...new Set(['en', 'zh-TW', 'zh-CN', 'ja', 'ko'].map((k) => m.name[k]).filter((n) => n !== m.name[lang]))];
					const cell = r.find((c) => c.includes(' / ') || others.length === 1);
					same(page, `other names of ${m.name[lang]}`, cell ? unesc(cell).split(' / ') : null, others);
				}
				const wantSp = new Set(Object.values(P.materials).map((m) => m.sp));
				for (const m of Object.values(P.materials)) if (m.kind === 'concentrate' || m.kind === 'second' || m.kind === 'third') for (const s of m.characters) wantSp.add(P.characters[s].sp);
				same(page, 'sources in mc-ctrl/SilverPalaceWiki', p.sources.filter((u) => SP.test(u)).sort(), [...wantSp].sort());
			}
		}
	}
}
if (process.argv[1] === fileURLToPath(import.meta.url)) {
	const failures = [];
	checkProgression((page, message) => failures.push(`${page}: ${message}`));
	for (const f of failures) console.error('- ' + f);
	console.log(failures.length ? `FAIL: ${failures.length} progression problem(s)` : 'PASS: the progression data on every page equals records/progression.json');
	process.exit(failures.length ? 1 : 0);
}
