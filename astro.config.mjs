// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import sitemap from '@astrojs/sitemap';
import starlightLinksValidator from 'starlight-links-validator';
import { sitemapOptions } from './src/lib/sitemap.mjs';
import { ORIGIN, BASE, TITLE, DESCRIPTION } from './src/lib/site.mjs';
import { satteri } from '@astrojs/markdown-satteri';
import { hastBase, hastFootnotes } from './src/lib/hast-base.mjs';
import { existsSync, readFileSync } from 'node:fs';
import { anchorLabel } from './src/lib/anchor-label.mjs';

const has = (slug) =>
	[`${slug}.md`, `${slug}/index.md`].some((f) => existsSync(new URL(`./src/content/docs/${f}`, import.meta.url)));
const json = (file, fallback) => {
	const url = new URL(file, import.meta.url);
	return existsSync(url) ? JSON.parse(readFileSync(url, 'utf-8')) : fallback;
};
// The slugs of each section's pages, in the order the sidebar lists them: `characters` and
// `versions` written by the pipeline, `systems` kept by hand with its hand-written pages.
const lists = { characters: [], versions: [], systems: [], ...json('./src/sidebar.json', {}) };
// The guide pages of the community section (../COMMUNITY.md), written with that section.
const guideSlugs = json('./src/community-guides.json', []);
/** Sidebar items for the slugs whose page exists. */
const items = (slugs) => slugs.filter(has).map((slug) => ({ slug }));
/** A group whose first slug is its index page; without that page the group is left out. */
const group = (label, translations, slugs, collapsed = false) => {
	const list = has(slugs[0]) ? items(slugs) : [];
	return list.length ? [{ label, translations, collapsed, items: list }] : [];
};

export default defineConfig({
	site: ORIGIN,
	base: BASE || undefined,
	trailingSlash: 'always',
	// Content links are written without the sub-path; this adds it in the HTML.
	// No smart quotes: they change headings and the game's own text where a page quotes it.
	markdown: { smartypants: false, processor: satteri({ hastPlugins: [hastBase, hastFootnotes] }) },
	integrations: [
		// Added here so that it takes options; Starlight then leaves its own copy out.
		sitemap(sitemapOptions()),
		starlight({
			tableOfContents: { minHeadingLevel: 2, maxHeadingLevel: 2 },
			title: TITLE,
			description: DESCRIPTION,
			defaultLocale: 'root',
			locales: {
				root: { label: 'English', lang: 'en' },
				'zh-tw': { label: '繁體中文', lang: 'zh-TW' },
				'zh-cn': { label: '简体中文', lang: 'zh-CN' },
				ja: { label: '日本語', lang: 'ja' },
				ko: { label: '한국어', lang: 'ko' },
			},
			// Each group is shown only when its index page exists, in this order; the header links
			// the first page of each (SiteTitle.astro).
			sidebar: [
				...group(
					'Characters',
					{ 'zh-TW': '角色', 'zh-CN': '角色', ja: 'キャラクター', ko: '캐릭터' },
					['characters', ...lists.characters.map((s) => `characters/${s}`)],
				),
				...group(
					'Versions',
					{ 'zh-TW': '版本', 'zh-CN': '版本', ja: 'バージョン', ko: '버전' },
					['versions', ...lists.versions.map((s) => `versions/${s}`)],
				),
				...group(
					'Systems',
					{ 'zh-TW': '系統', 'zh-CN': '系统', ja: 'システム', ko: '시스템' },
					['systems', ...lists.systems.map((s) => `systems/${s}`)],
				),
				...group(
					'Community guides',
					{ 'zh-TW': '社群攻略', 'zh-CN': '社群攻略', ja: 'コミュニティ攻略', ko: '커뮤니티 공략' },
					['community', ...guideSlugs.map((s) => `community/${s}`)],
				),
			],
			// Placeholder skin: the frame every site shares and neutral colours. The look is designed later (../LOOK.md).
			customCss: ['./src/styles/silver.css'],
			components: {
				// Three overrides: the site name with its links, the answer above the body with the page notes after it, and the theme buttons.
				SiteTitle: './src/components/SiteTitle.astro',
				MarkdownContent: './src/components/MarkdownContent.astro',
				ThemeSelect: './src/components/ThemeSelect.astro',
			},
			routeMiddleware: './src/routeData.ts',
			credits: false,
			pagination: false,
			expressiveCode: {
				themes: ['night-owl', 'github-light'],
				// `patch` gets diff colours but keeps the literal +/- in the page text.
				// The `diff` language is not used: Expressive Code draws its +/- with CSS,
				// so an agent reading the HTML would not see which lines were added or removed.
				shiki: { langAlias: { patch: 'diff' } },
				styleOverrides: { borderRadius: '0', borderWidth: '1px', frames: { shadowColor: 'transparent' } },
			},
			plugins: [
				starlightLinksValidator({
					exclude: ['/**/*.md', '/*.md', '/llms.txt', '/**/llms.txt', '/index.json', '/**/index.json', '/**/art/**'],
				}),
			],
		}),
		// After Starlight: moves the heading anchor's hidden label to aria-label.
		anchorLabel(),
	],
});
