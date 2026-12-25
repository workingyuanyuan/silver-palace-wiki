// Compares the sources of this site with what its pages were written from.
// upstream/README.md says what is watched, what each line of the report means and how to
// update the pages.
//
//   pnpm upstream            report. Exit 0: no difference. 1: differences. 2: the check could not be made
//   pnpm upstream --write    also record the notices seen, the cited notices' text, the official
//                            character text and the game data head in upstream/manifest.json
//                            (exit 0 whatever it reports)
//
// A line whose `kind: id` is a key of upstream/held.json is printed as `held: <line> — <reason>`,
// does not count as a difference, and --write does not record it.
//
// A line names a notice id, a character index, a language or a commit: never a title or a name,
// which can name a character that is not released.
//
// Five things are watched:
//
//   1. The official notice list in English: an id that records/notices.json does not cite and
//      the manifest does not know.
//   2. The text of every notice records/notices.json cites, in all five languages.
//   3. The official site's character text (latest.json, `characters.<n>.*`), in all five languages.
//   4. The game data (AmicBeam/silver_palace_lab): the newest commit that touches the pinned
//      path against the last one that touched it at the commit in records/pins.json (every file of
//      the path, release-talents.json included).
//   5. The game client data version sp.csxylic.com publishes (the footer of one character page)
//      against the version the pages were written from (records/pins.json gameVersion): the skill,
//      本性, stat, ascension, talent and material pages read there (pipeline/fetch_gametext.py).

import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const MANIFEST = join(ROOT, 'upstream/manifest.json');
const HELD = join(ROOT, 'upstream/held.json');
const write = process.argv.includes('--write');

const SITE = 'https://silverpalace.elementagames.com';
const LIST = (page) => `${SITE}/server/index.php/home/news_list?lang=en-us&page=${page}`;
const DETAIL = (lang, id) => `${SITE}/server/index.php/home/news_detail?lang=${lang}&id=${id}`;
const UI = (lang) => `https://s.elementagames.com/uploads/activity_text/83abc9c8a39261d6eb9e15a27a401630/prod/${lang}/latest.json`;
const LANGS = ['en-us', 'zh-tw', 'zh-cn', 'ja-jp', 'ko-kr'];
const MAX_PAGES = 30;
const BANNER_TITLE = /repertoire|monologue/i;
const VERSION_TITLE = /version|update notes|patch notes/i;
const MAINTENANCE_TITLE = /maintenance/i;
// The official API answers a plain client; a browser User-Agent keeps it from treating the
// check as a bot.
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36';

const json = (path, fallback) => (existsSync(path) ? JSON.parse(readFileSync(path, 'utf8')) : fallback);
const hash = (value) => createHash('sha256').update(JSON.stringify(value)).digest('hex').slice(0, 16);

class NotMade extends Error {}

async function get(url) {
	const headers = { 'User-Agent': url.startsWith('https://api.github.com/') ? 'docs-site-upstream-check' : UA };
	if (url.startsWith('https://api.github.com/') && process.env.GITHUB_TOKEN) headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`;
	let last;
	for (let attempt = 0; attempt < 2; attempt++) {
		try {
			const res = await fetch(url, { headers, signal: AbortSignal.timeout(60_000) });
			if (!res.ok) throw new NotMade(`${url} answered ${res.status}`);
			return await res.json();
		} catch (e) {
			last = e;
		}
	}
	throw new NotMade(`${url}: ${last.message}`);
}

async function getText(url) {
	let last;
	for (let attempt = 0; attempt < 2; attempt++) {
		try {
			const res = await fetch(url, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(60_000) });
			if (!res.ok) throw new Error(`answered ${res.status}`);
			return await res.text();
		} catch (e) {
			last = e;
		}
	}
	throw new Error(last.message);
}

async function main() {
	const manifest = json(MANIFEST, null);
	const held = json(HELD, {});
	if (!manifest && !write) throw new NotMade('upstream/manifest.json is missing; run --write once the pages agree with the sources');
	const notices = json(join(ROOT, 'records/notices.json'), {});
	const pins = json(join(ROOT, 'records/pins.json'), {}).lab;
	const lines = [];
	const notes = [];

	// 1. New notices
	const cited = new Set(Object.values(notices).filter((n) => typeof n === 'object').map((n) => String(n['en-us'])));
	const known = new Set(manifest?.notices?.known || []);
	const seen = [];
	for (let page = 1; page <= MAX_PAGES; page++) {
		const batch = (await get(LIST(page)))?.data?.list;
		if (!Array.isArray(batch)) throw new NotMade(`the notice list page ${page} has no list`);
		if (!batch.length) break;
		for (const n of batch) {
			const id = String(n.id);
			seen.push(id);
			if (cited.has(id) || known.has(id)) continue;
			const day = n.publish_date || 'undated';
			if (BANNER_TITLE.test(n.title)) lines.push(`new banner notice: ${id}: posted ${day}`);
			else if (VERSION_TITLE.test(n.title)) {
				lines.push(`new version notice: ${id}: posted ${day}`);
				if (existsSync(join(ROOT, 'records/community/sources.json'))) {
					lines.push(`community section may be old: ${id}: look for guides of the new version (community/)`);
				}
			} else if (MAINTENANCE_TITLE.test(n.title)) lines.push(`new maintenance notice: ${id}: posted ${day}`);
			else notes.push(`note: new notice: ${id}: posted ${day}`);
		}
	}
	if (!seen.length) throw new NotMade('the notice list returned no notices');

	// 2. The cited notices' text
	const noticeHash = {};
	for (const [key, n] of Object.entries(notices)) {
		if (typeof n !== 'object') continue;
		for (const lang of LANGS) {
			if (!n[lang]) continue;
			const d = (await get(DETAIL(lang, n[lang])))?.data;
			if (!d || typeof d.content !== 'string') throw new NotMade(`notice ${lang} ${n[lang]} has no text`);
			const h = hash([d.title, d.content]);
			noticeHash[`${lang}/${n[lang]}`] = h;
			const before = manifest?.noticeHash?.[`${lang}/${n[lang]}`];
			if (manifest && before !== h) lines.push(`cited notice changed: ${lang}/${n[lang]}: ${key}`);
		}
	}

	// 3. The official character text
	const charHash = {};
	for (const lang of LANGS) {
		const ui = await get(UI(lang));
		const byIndex = {};
		for (const [k, v] of Object.entries(ui)) {
			const m = /^characters\.(\d+)\.(\w+)$/.exec(k);
			if (m) (byIndex[m[1]] ||= {})[m[2]] = v;
		}
		if (!Object.keys(byIndex).length) throw new NotMade(`latest.json ${lang} has no characters`);
		for (const [i, fields] of Object.entries(byIndex)) {
			const h = hash(fields);
			charHash[`${lang}/${i}`] = h;
			const before = manifest?.charHash?.[`${lang}/${i}`];
			if (manifest && before === undefined) lines.push(`new official character: ${lang}/${i}: index ${i}`);
			else if (manifest && before !== h) lines.push(`official character text changed: ${lang}/${i}: index ${i}`);
		}
	}

	// 4. Game data
	// The pin need not touch the data path itself: compare the newest commit that does with the
	// last one that did at the pin.
	const commits = (q) => get(`https://api.github.com/repos/${pins.repo}/commits?path=${pins.path}&per_page=1${q}`);
	const head = (await commits(''))?.[0]?.sha;
	const atPin = (await commits(`&sha=${pins.commit}`))?.[0]?.sha;
	if (!head || !atPin) throw new NotMade(`GitHub returned no commit for ${pins.repo}/${pins.path}`);
	if (head !== atPin && head !== manifest?.dataHead) lines.push(`new game data: ${head.slice(0, 10)}: pinned ${pins.commit.slice(0, 10)}`);

	// 5. sp.csxylic.com's client data version. A failed read is a line, not `check not made`: the
	// official sources above were compared, and the fan site may refuse a runner's address.
	{
		const roster = json(join(ROOT, 'records/characters.json'), []);
		const page = `https://sp.csxylic.com/characters/${roster[0]?.id ?? '1503'}/`;
		try {
			const v = /data-i18n="footerDataVersion">[^<]*<\/span>(?:\s*<[^>]+>)*\s*v([0-9.]+)/.exec(await getText(page))?.[1];
			if (!v) lines.push(`game text source not read: sp.csxylic.com: no data version on ${page}`);
			else if (v !== pins.gameVersion) lines.push(`game text source moved: sp.csxylic.com: data ${v}, pages written from ${pins.gameVersion}`);
		} catch (e) {
			lines.push(`game text source not read: sp.csxylic.com: ${page} ${e.message}`);
		}
	}

	const keyOf = (line) => line.split(': ').slice(0, 2).join(': ');
	const isHeld = (line) => Object.hasOwn(held, keyOf(line));
	const diffs = lines.filter((l) => !isHeld(l));
	for (const l of lines.filter(isHeld)) console.log(`held: ${l} — ${held[keyOf(l)]}`);
	for (const key of Object.keys(held)) if (!lines.some((l) => l.startsWith(key + ':'))) console.log(`note: held, not reported: ${key}`);
	for (const l of diffs) console.log(l);
	for (const n of notes) console.log(n);
	console.log(`${diffs.length} difference(s), ${notes.length} note(s)`);

	if (write) {
		// A held line is not recorded, so that it is reported (as held) until its wait ends.
		const heldLines = lines.filter(isHeld);
		const heldIds = new Set(heldLines.map((l) => l.split(': ')[1]));
		const keep = (map, old) => Object.fromEntries(Object.entries(map).map(([k, v]) => [k, heldIds.has(k) ? old?.[k] : v]).filter(([, v]) => v !== undefined));
		const record = {
			_about: 'Written by `pnpm upstream --write` (scripts/upstream.mjs, upstream/README.md). Do not edit by hand.',
			notices: { known: [...new Set([...known, ...seen.filter((id) => !heldIds.has(id))])].sort((a, b) => a - b) },
			noticeHash: keep(noticeHash, manifest?.noticeHash),
			charHash: keep(charHash, manifest?.charHash),
			dataHead: heldLines.some((l) => l.startsWith('new game data:')) ? manifest?.dataHead : head,
		};
		mkdirSync(dirname(MANIFEST), { recursive: true });
		writeFileSync(MANIFEST, JSON.stringify(record, null, 1) + '\n');
		console.log('wrote upstream/manifest.json');
		return 0;
	}
	return diffs.length ? 1 : 0;
}

main().then(
	(code) => process.exit(code),
	(e) => {
		console.log(`check not made: ${e.message}`);
		process.exit(2);
	}
);
