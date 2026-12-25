// Acceptance checks on the built site in dist/. Run with `pnpm check` after `pnpm build`.
// Fails (exit 1) when an agent would get a worse page than a human does.
//
//  1. Pairing: every HTML page has a Markdown twin, an alternate link, a visible
//     link to the twin, and entries in llms.txt and index.json.
//  2. Clean Markdown: no JSX, no MDX imports, no `:::` directives.
//  3. First 5,000 characters: the answer, scope and caveat appear within the first
//     5,000 characters of the Markdown twin and of the text extracted from the HTML.
//  4. Equivalence: headings and code blocks extracted from the HTML match the twin, and so do
//     the headings a readability-style extractor keeps.
//  5. No decoration leak: marks the skin draws with CSS must not appear in the
//     text extracted from the HTML.
//     Home page: it links every page, or an index page that links it.
//  6. Language parity: every language has the same pages, dates, sources, names, code
//     blocks and link targets. No language is partial: a Starlight English fallback at
//     another language's address is an HTML page without a content entry and fails.
//  7. Bundles: each language's llms-small.txt carries every page's answer and caveat, and
//     llms-full.txt those of every page that inFullBundle keeps; a hidden pointer to the
//     Markdown twin survives extraction.
//  8. llms.txt: notes, bundles and other languages within the first 5,000 characters.
//  9. The 404 page links each language's home page and page list.
// 10. robots.txt names the sitemap and carries a Content-Signal line.
// 11. The header links the first page of each sidebar section (characters, versions, systems,
//     community guides); the page notes link the Markdown twin, llms.txt and index.json; no text in <main>
//     is about the site or the page; the body does not open with a paragraph after the
//     answer line; every footnote links a listed source; under community/ every judgment names
//     its source (scripts/check-page-text.mjs).
// 12. Heading levels: h2, h3 and h4 get smaller in that order at a phone width and on wide
//     windows (scripts/check-headings.mjs).
// 13. Game text: every skill, 本性, Motive, gear set and catalyst name and text on a page equals
//     records/gametext.json for its language, and its sources are the pages it was read from
//     (scripts/check-gametext.mjs).
// 14. Progression data: base stats, talents, ascension and skill materials on each character page,
//     and the tables of systems/character-progression and systems/upgrade-materials, equal
//     records/progression.json in every language (scripts/check-progression.mjs).
// 14b. Challenges, gifts, each character's Gifting Guide, the Reactor rules, the Implement slots and
//     the materials' access paths equal records/challenges.json, acquaintances.json and systems.json
//     (scripts/check-systems.mjs).
// 15. Prose ledger: every unit of the site's own prose has been read against
//     scripts/prose-rubric.md and is recorded in reviews/prose-ledger.json (scripts/prose-review.mjs).
// Being found: title, description, canonical, hreflang and sitemap (scripts/check-found.mjs).
//
// Speed (scripts/check-pool.mjs): the checks that parse a page's HTML run in worker threads, and
// their result is kept under a hash of the page's files and these scripts, so an unchanged page
// is not parsed again. The checks that compare a page with the rest of the site (llms.txt,
// index.json, bundles, other languages) run on every page every time.

import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { SITE, LOCALES, LLMS_NOTES, localeOf, bareId, idInLocale, htmlPath, mdPath, llmsPath, withBase, inFullBundle } from '../src/lib/site.mjs';
import { bundlePath } from '../src/lib/llms.mjs';
import { readPages } from '../src/lib/content-index.mjs';
import { checkFound, headFacts } from './check-found.mjs';
import { checkHeaderAndOutputs, checkSelfReference, checkOpening, checkFootnotes, checkCommunity } from './check-page-text.mjs';
import { checkProse } from './prose-review.mjs';
import { checkHeadings } from './check-headings.mjs';
import { checkGametext, GAME_TEXT_SOURCE } from './check-gametext.mjs';
import { checkProgression } from './check-progression.mjs';
import { checkSystems } from './check-systems.mjs';
import { runPool, servePool, poolTask, PageCache, hash, fileHash, codeHash } from './check-pool.mjs';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const DIST = fileURLToPath(new URL('../dist/', import.meta.url));
const LIMIT = 5000;
// The top-level sidebar groups, in order, by the id of their first page (astro.config.mjs).
const hasPage = (id) => ['.md', '/index.md'].some((ext) => existsSync(new URL(`../src/content/docs/${id}${ext}`, import.meta.url)));
const SECTIONS = ['characters', 'versions', 'systems', 'community'].filter(hasPage);
// Section index pages that the home page links within its first 5,000 extracted characters, in
// every language where they exist; each lists the pages of its section. Add each index page as
// its section is written.
const INDEX_PAGES = ['characters', 'versions', 'systems', 'community'];

// Each language's page cites its own language's edition of an official notice or page
// (`/<lang>/newsDetail?id=<n>`, `/<lang>/roles`): the notice has another id in each language,
// mapped in records/notices.json. The parity check counts the editions of one notice as one source.
const NOTICES = JSON.parse(readFileSync(new URL('../records/notices.json', import.meta.url), 'utf8'));
const NOTICE_KEY = new Map();
for (const [key, editions] of Object.entries(NOTICES)) {
	if (key.startsWith('_')) continue;
	for (const [lang, n] of Object.entries(editions)) if (lang !== 'date') NOTICE_KEY.set(`${lang}:${n}`, key);
}
function sourceKey(url) {
	const m = url.match(/^https:\/\/silverpalace\.elementagames\.com\/([a-z]{2}-[a-z]{2})\/(newsDetail\?id=(\d+)|roles)$/);
	if (!m) return url;
	return m[3] ? `notice:${NOTICE_KEY.get(`${m[1]}:${m[3]}`) ?? `${m[1]}:${m[3]}`}` : 'official:roles';
}
const read = (path) => readFileSync(join(DIST, path), 'utf8');
const normalize = (text) => text.replace(/\s+/g, ' ').trim();
const fileOf = (id) => (htmlPath(id) + 'index.html').slice(1);
const isHome = (id) => id === 'index' || LOCALES.some((l) => l.dir === id);

/** Fenced code blocks of a Markdown string, as trimmed strings. */
function codeBlocks(markdown) {
	return [...markdown.matchAll(/^```[^\n]*\n([\s\S]*?)^```/gm)].map((m) => m[1].trim());
}
/** ATX headings of a Markdown string outside code blocks, as `level text`. */
function headings(markdown) {
	const withoutCode = markdown.replace(/^```[^\n]*\n[\s\S]*?^```/gm, '');
	return [...withoutCode.matchAll(/^(#{1,6}) (.+)$/gm)].map((m) => `${m[1].length} ${m[2].trim()}`);
}

// jsdom, Readability and Turndown load only where a page is parsed: a run whose pages are all
// cached does without them.
const require = createRequire(import.meta.url);
let parser;
const loadParser = () => {
	if (!parser) {
		const TurndownService = require('turndown');
		parser = {
			JSDOM: require('jsdom').JSDOM,
			Readability: require('@mozilla/readability').Readability,
			turndown: new TurndownService({ headingStyle: 'atx', codeBlockStyle: 'fenced' }),
		};
	}
	return parser;
};
// A JSDOM window holds its whole document until it is closed and the event loop has turned;
// with long pages the checks run out of memory unless each page's windows are closed and the
// loop yields before the next page (scripts/check-pool.mjs yields).
const openWindows = [];
const jsdom = (html, options) => {
	const dom = new (loadParser().JSDOM)(html, options);
	openWindows.push(dom.window);
	return dom;
};
const closeWindows = () => {
	while (openWindows.length) openWindows.pop().close();
};

/**
 * The checks of one page that parse its HTML. They read the page's HTML and Markdown twin, its
 * frontmatter, the sidebar sections and, on a home page, the pages of its language that it links:
 * the cache key covers exactly these. Returns the problems and the <head> facts for check-found.
 */
function checkPageHtml({ id, data, mine }) {
	const out = [];
	const fail = (page, message) => out.push(`${page}: ${message}`);
	const { Readability, turndown } = loadParser();
	const md = read(mdPath(id).slice(1));
	const html = read(fileOf(id));
	const dom = jsdom(html, { url: SITE + htmlPath(id) });
	const doc = dom.window.document;
	const head = headFacts(doc.head);

	// 1. Pairing
	const alternate = doc.querySelector('link[rel="alternate"][type="text/markdown"]');
	if (alternate?.getAttribute('href') !== SITE + mdPath(id)) fail(id, 'missing or wrong <link rel="alternate" type="text/markdown">');
	if (!doc.querySelector(`main a[href="${withBase(mdPath(id))}"]`)) fail(id, 'no visible link to the Markdown twin inside <main>');
	if (!doc.querySelector('script[type="application/ld+json"]')) fail(id, 'missing JSON-LD');

	// 7. The pointer for agents
	const note = doc.querySelector('main .agent-note');
	if (!note?.textContent.includes(SITE + mdPath(id)) || !note.textContent.includes(SITE + llmsPath(localeOf(id)))) fail(id, 'missing hidden pointer to the Markdown twin and the page list');
	if (note && (note.hasAttribute('hidden') || note.getAttribute('aria-hidden') === 'true' || note.getAttribute('style'))) {
		fail(id, 'the pointer for agents must be hidden by CSS class only, or extractors drop it');
	}

	// 3. First 5,000 characters of the HTML.
	const required = [
		['answer', data.description],
		['scope', data.appliesTo],
		['caveat', data.caveat],
	];
	// Readability changes the document it reads: it reads a copy made before anything is removed.
	const pristine = doc.cloneNode(true);
	// Worst case for HTML: a fetch tool that keeps the whole body, navigation included.
	for (const el of doc.querySelectorAll('script, style, template, svg')) el.remove();
	const bodyHead = normalize(doc.body.textContent).slice(0, LIMIT);
	for (const [name, text] of required) {
		if (!bodyHead.includes(normalize(String(text)))) fail(id, `${name} not within the first ${LIMIT} characters of the full HTML text`);
	}

	// 4. Equivalence, on the article that a readability-style extractor keeps.
	const article = new Readability(pristine).parse();
	const mainEl = doc.querySelector('main');
	const extracted = turndown.turndown(mainEl.innerHTML);
	const mdBody = md.slice(md.indexOf('\n---\n') + 5);
	// The twin may escape Markdown punctuation in a heading (`\#2`); the page shows it unescaped.
	const wantHeadings = headings(mdBody).map((h) => normalize(h.replace(/\\([!-/:-@[-`{-~])/g, '$1').replace(/\\/g, '').replace(/`/g, '')));
	const gotHeadings = headings(extracted)
		.filter((h) => !h.startsWith('1 '))
		.map((h) => normalize(h.replace(/\\/g, '').replace(/`/g, '')));
	if (JSON.stringify(wantHeadings) !== JSON.stringify(gotHeadings)) {
		fail(id, `headings differ between HTML and Markdown twin\n    md:   ${wantHeadings.join(' | ')}\n    html: ${gotHeadings.join(' | ')}`);
	}
	// The same headings on the article a readability-style extractor keeps: a heading it
	// drops leaves the rows below it under the previous heading (Starlight's anchor label as
	// link text did this to short headings; src/lib/anchor-label.mjs moves it to aria-label).
	const keptHeadings = article ? headings(turndown.turndown(article.content))
		.filter((h) => !h.startsWith('1 '))
		.map((h) => normalize(h.replace(/\\/g, '').replace(/`/g, ''))) : [];
	if (JSON.stringify(wantHeadings) !== JSON.stringify(keptHeadings)) {
		fail(id, `a readability-style extractor drops headings\n    md:   ${wantHeadings.join(' | ')}\n    kept: ${keptHeadings.join(' | ')}`);
	}
	const wantCode = codeBlocks(mdBody).map(normalize);
	const gotCode = [...mainEl.querySelectorAll('pre')].map((pre) => {
		const lines = [...pre.querySelectorAll('.ec-line')];
		const text = lines.length ? lines.map((l) => l.textContent).join('\n') : pre.textContent;
		return normalize(text);
	});
	if (JSON.stringify(wantCode) !== JSON.stringify(gotCode)) {
		fail(id, `code blocks differ between HTML (${gotCode.length}) and Markdown twin (${wantCode.length})`);
		for (let i = 0; i < Math.max(wantCode.length, gotCode.length); i++) {
			if (wantCode[i] !== gotCode[i]) {
				out.push(`    block ${i + 1}\n      md:   ${wantCode[i]}\n      html: ${gotCode[i]}`);
				break;
			}
		}
	}
	if (!article || !normalize(article.textContent).includes(normalize(String(data.description)))) {
		fail(id, 'a readability-style extractor does not keep the answer');
	}
	if (article && !article.textContent.includes(SITE + mdPath(id))) {
		fail(id, 'a readability-style extractor does not keep the pointer to the Markdown twin');
	}

	// The home page reaches every page of its language in at most two steps: it links the
	// page itself, or an index page that links it, each within the first 5,000 characters
	// an extractor returns. A page that neither lists is one an agent cannot find.
	if (isHome(id)) {
		// A game wiki's home page shows an official key visual of the game (root AGENTS.md, Visible page).
		if (!/<img[^>]+src="[^"]*\/art\/key-visual\.webp"/.test(html)) fail(id, 'the home page shows no key visual (/art/key-visual.webp)');
		// A game wiki's home page says in its answer line what the game is: its name and when it came out,
		// not a list of what the site holds (root AGENTS.md, Content contract).
		{
			const game = String(data.title).replace(/\s*(wiki|위키)$/i, '');
			if (!String(data.description).includes(game) || !/\d{4}-\d{2}-\d{2}/.test(String(data.description)))
				fail(id, `the home page's description does not say what ${game} is (its name and its release date)`);
		}
		const head = turndown.turndown(article?.content ?? '').slice(0, LIMIT);
		const prefix = id === 'index' ? '' : id + '/';
		for (const ix of INDEX_PAGES) {
			const ixId = prefix + ix;
			if (!mine.includes(ixId)) continue;
			const link = [`(${withBase(htmlPath(ixId))})`, `(${SITE}${htmlPath(ixId)})`];
			if (!link.some((l) => head.includes(l))) fail(id, `link to the index page ${htmlPath(ixId)} is not within the first ${LIMIT} extracted characters`);
		}
		const direct = mine.filter((other) => head.includes(`(${withBase(htmlPath(other))})`) || head.includes(`(${SITE}${htmlPath(other)})`));
		const indexHeads = direct.map((other) => {
			const parsed = new Readability(jsdom(read(fileOf(other)), { url: SITE + htmlPath(other) }).window.document).parse();
			return turndown.turndown(parsed?.content ?? '').slice(0, LIMIT);
		});
		for (const other of mine) {
			if (direct.includes(other)) continue;
			const link = [`(${withBase(htmlPath(other))})`, `(${SITE}${htmlPath(other)})`];
			if (!indexHeads.some((h) => link.some((l) => h.includes(l)))) {
				fail(id, `${htmlPath(other)} is linked neither from the home page nor from an index page it links, within the first ${LIMIT} extracted characters`);
			}
		}
	}

	// Header, page notes and page text (scripts/check-page-text.mjs): the header links the
	// sections in the sidebar's order, the page notes link the twin, llms.txt and index.json,
	// and no text in <main> is about the site or the page.
	checkHeaderAndOutputs(doc, id, fail, {
		sections: SECTIONS.map((s) => withBase(htmlPath(idInLocale(s, localeOf(id))))),
		outputs: [withBase(mdPath(id)), withBase(llmsPath(localeOf(id))), withBase('/index.json')],
	});
	checkSelfReference(doc, id, fail);
	checkOpening(doc, id, fail);
	checkFootnotes(doc, id, fail, (data.sources || []).map((s) => s.url.replace(/\/$/, '')));
	// The community section (../COMMUNITY.md): every judgment links its source or names one its h2 section linked.
	if (/^community(\/|$)/.test(bareId(id))) checkCommunity(doc, id, fail, (data.sources || []).map((s) => s.url.replace(/\/$/, '')));

	// 5. No decoration leak into extracted text.
	const visible = normalize(doc.body.textContent);
	for (const [name, pattern] of [
		// Add a pattern here for every piece of text the skin draws with CSS `content`. The skin
		// (src/styles/silver.css) draws the footnote back-link glyph, the Roman numeral in each
		// h2 medallion (checked on the headings below), and the brackets round a footnote mark,
		// which are too common in code to match; the star before the site name (SiteTitle.astro),
		// the dot under the title and the clip on the page notes are shapes with empty content.
		['footnote back-link glyph', /↩/],
	]) {
		if (pattern.test(visible)) fail(id, `decoration leaked into page text: ${name}`);
	}
	for (const h of doc.querySelectorAll('.sl-markdown-content h2')) {
		if (/^[IVXLC]+\b[.:、．\s]/.test(normalize(h.textContent))) fail(id, `decoration leaked into page text: Roman numeral in h2 "${normalize(h.textContent)}"`);
	}

	closeWindows();
	return { failures: out, head };
}

// 9. A wrong URL is not a dead end: the 404 page links each language's home and page list.
function checkNotFound() {
	const out = [];
	const notFound = jsdom(read('404.html')).window.document;
	for (const locale of LOCALES) {
		for (const href of [locale.dir ? `/${locale.dir}/` : '/', llmsPath(locale)].map(withBase)) {
			if (!notFound.querySelector(`main a[href="${href}"]`)) out.push(`404.html: no link to ${href}`);
		}
	}
	closeWindows();
	return { failures: out };
}

const TASKS = { page: checkPageHtml, notFound: checkNotFound };

if (poolTask('check-dist')) {
	await servePool((item) => TASKS[item.task](item));
} else {
	await main();
}

async function main() {
	const failures = [];
	const fail = (page, message) => failures.push(`${page}: ${message}`);

	if (!existsSync(DIST)) {
		console.error('dist/ not found. Run `pnpm build` first.');
		process.exit(1);
	}

	const cache = new PageCache(ROOT, 'check-dist');
	const code = codeHash(ROOT);
	const pages = readPages({ cache, key: (text) => hash(code, text) });
	const byId = new Map(pages.map((p) => [p.id, p]));
	const ids = new Set(byId.keys());
	const english = pages.filter((p) => localeOf(p.id) === LOCALES[0]);

	// The prose ledger reads every page in threads of its own; it runs alongside the checks below.
	const prose = [];
	const proseDone = checkProse((page, message) => prose.push(`${page}: ${message}`), DIST).catch((error) => error);

	// Language parity: every English page exists in every language, and every page has an English one.
	for (const { id } of english) {
		for (const locale of LOCALES.slice(1)) {
			const otherId = idInLocale(id, locale);
			if (!ids.has(otherId)) fail(otherId, `missing: no ${locale.label} version of ${id}`);
		}
	}
	for (const { id } of pages) {
		if (!ids.has(bareId(id))) fail(id, `no English page ${bareId(id)}`);
	}

	/** Prose of a Markdown body: code blocks removed. */
	const prose_ = (body) => body.replace(/^```[^\n]*\n[\s\S]*?^```/gm, '');
	/** Whether an internal link names a file (an image) rather than a page. */
	const isFile = (path) => /\.[a-z0-9]+$/i.test(path);
	/** Page id named by an internal link path: `/ja/operators/` -> `ja/operators`, `/` -> `index`. */
	function idFromLink(path) {
		const trimmed = path.replace(/^\/+|\/+$/g, '');
		return trimmed === '' ? 'index' : trimmed;
	}
	/** Internal link paths of a body outside code, in order. */
	const internalLinks = (body) => [...prose_(body).matchAll(/\]\((\/[^)\s#]*)/g)].map((m) => m[1]);
	/** Link targets of a body: pages without their language prefix, files as written. */
	const linkTargets = (body) => new Set(internalLinks(body).map((path) => (isFile(path) ? path : bareId(idFromLink(path)))));

	/** Each language's llms.txt, by locale. */
	const llmsTxt = new Map(LOCALES.map((l) => [l, read(llmsPath(l).slice(1))]));
	const indexJson = JSON.parse(read('index.json'));
	const listedTwins = new Set(indexJson.pages.map((p) => p.markdown));
	/**
	 * Whether a bundle, whitespace collapsed, holds a text (whitespace collapsed). The bundle is read
	 * once. A text found in the bundle as written is found in it collapsed too, since the text has
	 * no runs of whitespace and neither starts nor ends with any; the bundle is collapsed only for a
	 * text it does not hold as written. Each search starts where the last one matched, as the
	 * bundle lists the pages in about the order they are checked; then it searches from the start.
	 */
	const bundles = new Map();
	const inBundle = (locale, set, text) => {
		const path = bundlePath(locale, set);
		if (!bundles.has(path)) bundles.set(path, { raw: read(path.slice(1)), collapsed: null, at: 0 });
		const b = bundles.get(path);
		let i = b.raw.indexOf(text, b.at);
		if (i < 0) i = b.raw.indexOf(text);
		if (i >= 0) {
			b.at = i;
			return true;
		}
		b.collapsed ??= normalize(b.raw);
		return b.collapsed.includes(text);
	};
	/** Markdown twins, each read once. */
	const twins = new Map();
	const readTwin = (id) => {
		if (!twins.has(id)) twins.set(id, read(mdPath(id).slice(1)));
		return twins.get(id);
	};

	// Every HTML file in dist must belong to a known page (or be the 404 page).
	function htmlFiles(dir) {
		return readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
			e.isDirectory()
				? e.name.startsWith('_') || e.name === 'pagefind'
					? []
					: htmlFiles(join(dir, e.name))
				: e.name.endsWith('.html')
					? [relative(DIST, join(dir, e.name)).replace(/\\/g, '/')]
					: []
		);
	}
	const expectedHtml = new Set(pages.map((p) => fileOf(p.id)));
	/** Work for the threads: each item with the key of its cached result. */
	const work = [];
	for (const file of htmlFiles(DIST)) {
		if (file === '404.html' || expectedHtml.has(file)) continue;
		fail(file, 'HTML page without a content entry (a Starlight fallback for a page its language lacks?)');
	}
	// Per page: the checks against the rest of the site here, every time; the checks that parse
	// the page's HTML in the threads, unless the cache holds their result.
	/** Page id -> problems found here, in page order; the threads' problems follow each page's. */
	const own = new Map();
	const htmlHash = new Map();
	const present = pages.filter(({ id }) => {
		if (!existsSync(join(DIST, fileOf(id)))) {
			fail(id, `missing HTML page ${fileOf(id)}`);
			return false;
		}
		if (!existsSync(join(DIST, mdPath(id).slice(1)))) {
			fail(id, `missing Markdown twin ${mdPath(id).slice(1)}`);
			return false;
		}
		htmlHash.set(id, fileHash(join(DIST, fileOf(id))));
		return true;
	});
	for (const { id, data, body } of present) {
		const out = [];
		own.set(id, out);
		const failHere = (page, message) => out.push(`${page}: ${message}`);
		const md = readTwin(id);

		// 1. Pairing, 7. Bundles
		if (!llmsTxt.get(localeOf(id)).includes(SITE + mdPath(id))) failHere(id, `Markdown twin not listed in ${llmsPath(localeOf(id))}`);
		if (!listedTwins.has(SITE + mdPath(id))) failHere(id, 'page not listed in index.json');
		for (const set of inFullBundle(id) ? ['full', 'small'] : ['small']) {
			for (const t of [data.description, data.caveat]) {
				if (!inBundle(localeOf(id), set, normalize(String(t)))) failHere(id, `answer or caveat missing from ${bundlePath(localeOf(id), set)}`);
			}
		}

		// 2. Clean Markdown
		const mdProse = md.replace(/^```[^\n]*\n[\s\S]*?^```/gm, '').replace(/`[^`\n]*`/g, '');
		// An escaped \< is text (game text such as \<MARTHE 월간지\>), not a tag.
		if (/(?<!\\)<[A-Z][A-Za-z]*[\s/>]/.test(mdProse)) failHere(id, 'JSX component tag in Markdown twin');
		if (/^import\s.+from\s/m.test(mdProse)) failHere(id, 'MDX import in Markdown twin');
		if (/^:::/m.test(mdProse)) failHere(id, '`:::` directive in Markdown twin');

		// The answer under the title is one short sentence: LOCALES gives each language's limit
		// (English 110, Chinese 70, Japanese 70, Korean 90 characters).
		const maxAnswer = localeOf(id).maxDescription;
		// On a page about one thing (a character, a chapter, one character's community guide), the answer
		// line does not repeat the game's name: the reader is on that game's wiki (root AGENTS.md, Content
		// contract). The community index, tier list and beginner page are about a set and keep it.
		{
			const loc = localeOf(id);
			const bare = loc.dir && id.startsWith(loc.dir + '/') ? id.slice(loc.dir.length + 1) : id;
			const home = byId.get(loc.dir || 'index')?.data;
			if (home && (/^(characters|versions)\/./.test(bare) || /^community\/(?!tier-list$|beginner$)./.test(bare))) {
				const names = [home.title, ...(home.aliases ?? [])].map((n) => String(n).replace(/\s*(wiki|위키)$/i, '')).filter((n) => n.length >= 3);
				const hit = names.find((n) => String(data.description).includes(n));
				if (hit) failHere(id, `the answer line repeats the game's name (${hit}); the page is about one thing of the game`);
			}
		}
		if (String(data.description).length > maxAnswer) failHere(id, `description is ${String(data.description).length} characters; the limit is ${maxAnswer}`);

		// 3. First 5,000 characters of the Markdown twin.
		const mdHead = normalize(md.slice(0, LIMIT));
		for (const [name, text] of [
			['answer', data.description],
			['scope', data.appliesTo],
			['caveat', data.caveat],
		]) {
			if (!mdHead.includes(normalize(String(text)))) failHere(id, `${name} not within the first ${LIMIT} characters of the Markdown twin`);
		}

		// 6. Language parity
		const mine = localeOf(id);
		// Links stay inside the page's language and never lead to a page that language lacks.
		for (const path of internalLinks(body).filter((path) => !isFile(path))) {
			if (localeOf(idFromLink(path)) !== mine) failHere(id, `link ${path} leaves the page's language`);
			else if (!ids.has(idFromLink(path))) failHere(id, `link ${path} leads to no page`);
		}
		for (const other of LOCALES) {
			if (other === mine) continue;
			const otherId = idInLocale(id, other);
			if (!ids.has(otherId)) {
				// Reported once, above, for each English page a language lacks.
				continue;
			}
			const twin = byId.get(otherId).data;
			const same = (a, b) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);
			if (!same(data.lastVerified, twin.lastVerified)) failHere(id, `lastVerified differs from ${otherId}`);
			if (!same(data.effectiveDate, twin.effectiveDate)) failHere(id, `effectiveDate differs from ${otherId}`);
			// The page title in one language is an alias in the other, so compare the whole set of names.
			const names = (d) => (d.aliases ? [d.title, ...d.aliases].map(String).sort() : null);
			if (Boolean(data.aliases) !== Boolean(twin.aliases)) failHere(id, `aliases present in only one of ${id} and ${otherId}`);
			else if (data.aliases && !same(names(data), names(twin))) failHere(id, `title and aliases do not name the same set as ${otherId}`);
			// Game text comes from another edition in each language (AGENTS.md, Decisions); its sources are
			// checked against the records by scripts/check-gametext.mjs instead.
			const keys = (d) => d.sources?.filter((s) => !GAME_TEXT_SOURCE.test(s.url)).map((s) => sourceKey(s.url));
			if (!same(keys(data), keys(twin))) failHere(id, `source URLs differ from ${otherId}`);
			const otherMd = readTwin(otherId);
			if (!same(codeBlocks(md), codeBlocks(otherMd))) failHere(id, `code blocks differ from ${otherId}`);
			if (headings(md).length !== headings(otherMd).length) failHere(id, `number of headings differs from ${otherId}`);
			// The same link targets.
			const targets = (pageId) => [...linkTargets(byId.get(pageId).body)].sort();
			const a = targets(id);
			const b = targets(otherId);
			if (!same(a, b)) {
				failHere(id, `link targets differ from ${otherId}: only here ${a.filter((t) => !b.includes(t)).join(' ') || '-'}; only there ${b.filter((t) => !a.includes(t)).join(' ') || '-'}`);
			}
		}

		// A home page's check reads the pages of its language that it links.
		const mineIds = isHome(id) ? pages.filter((p) => p.id !== id && localeOf(p.id) === mine).map((p) => p.id) : [];
		work.push({
			item: { task: 'page', id, data, mine: mineIds },
			key: hash(code, 'page', id, data, SECTIONS, htmlHash.get(id), md, mineIds.map((other) => [other, htmlHash.get(other) ?? '-'])),
		});
	}
	work.push({ item: { task: 'notFound' }, key: hash(code, 'notFound', readFileSync(join(DIST, '404.html'))) });

	const todo = work.filter((w) => !cache.has(w.key));
	const results = await runPool(new URL(import.meta.url), 'check-dist', todo.map((w) => w.item));
	todo.forEach((w, n) => cache.set(w.key, results[n]));
	const fresh = new Map(todo.map((w, n) => [w, results[n]]));
	const resultOf = (w) => (fresh.has(w) ? fresh.get(w) : cache.get(w.key));
	const heads = new Map();
	for (const w of work) {
		const result = resultOf(w);
		if (w.item.task === 'page') {
			failures.push(...own.get(w.item.id), ...result.failures);
			heads.set(w.item.id, result.head);
		} else failures.push(...result.failures);
	}

	// 8. llms.txt: what an agent must know before it answers, the bundles and the other
	// languages all come within the first 5,000 characters, ahead of the page list.
	for (const locale of LOCALES) {
		const name = llmsPath(locale);
		const head = llmsTxt.get(locale).slice(0, LIMIT);
		// The community note (src/lib/llms.mjs) once the section has a page.
		const notes = [...LLMS_NOTES[locale.lang].notes, ...(SECTIONS.includes('community') ? [LLMS_NOTES[locale.lang].community] : [])];
		for (const note of notes) {
			if (!head.includes(note)) fail(name, `a note is not within the first ${LIMIT} characters`);
		}
		const links = [
			...['full', 'small'].map((set) => bundlePath(locale, set)),
			'/index.json',
			...LOCALES.filter((other) => other !== locale).map(llmsPath),
		];
		for (const link of links) {
			if (!head.includes(`${SITE}${link}`)) fail(name, `link to ${link} is not within the first ${LIMIT} characters`);
		}
		const listed = pages.filter((p) => localeOf(p.id) === locale);
		const beyond = listed.filter((p) => !head.includes(SITE + mdPath(p.id))).length;
		if (beyond) console.warn(`note: ${name} lists ${beyond} of ${listed.length} pages beyond its first ${LIMIT} characters`);
	}

	// 10. robots.txt names the sitemap and states how the content may be used.
	const robots = existsSync(join(DIST, 'robots.txt')) ? read('robots.txt') : '';
	if (!robots.includes(`Sitemap: ${SITE}/sitemap-index.xml`)) fail('robots.txt', 'missing or without the sitemap');
	if (!/^Content-Signal: /m.test(robots)) fail('robots.txt', 'no Content-Signal line');

	// 12. Heading levels get smaller from h2 to h4 in the skin's sizes.
	checkHeadings(fail);

	// 13. Game text equals records/gametext.json (scripts/check-gametext.mjs).
	checkGametext(fail);

	// 14. Progression data equals records/progression.json (scripts/check-progression.mjs).
	checkProgression(fail);

	// 14b. Data from records/challenges.json, acquaintances.json and systems.json (scripts/check-systems.mjs).
	checkSystems((m) => fail('check-systems', m));

	// 15. Prose ledger: text the site writes itself, read once by a reader.
	const proseError = await proseDone;
	if (proseError) throw proseError;
	failures.push(...prose);

	checkFound(DIST, pages, fail, { heads });
	cache.save();
	console.log(`note: ${work.length - todo.length} of ${work.length} page checks came from the cache (node_modules/.cache/check-dist/; CHECK_CACHE=0 runs them all)`);

	if (failures.length) {
		console.error(`FAIL: ${failures.filter((f) => !f.startsWith('    ')).length} problem(s) in ${pages.length} pages\n`);
		for (const f of failures) console.error('- ' + f);
		process.exit(1);
	}
	console.log(`PASS: ${pages.length} pages, each with a Markdown twin; all checks passed.`);
}
