// Site settings for scripts/prose-review.mjs (the prose ledger).
//
// - derived: locales a script writes from another (as Simplified Chinese from Traditional on
//   some sites); their prose is the source locale's, converted, and is read there. None yet:
//   every language's pages are written by hand.
// - skip(path, lang): text a page shows as the game gives it (names, skill texts, story lines),
//   which is the game's and not the site's prose. Nothing yet: no page shows game text.
//
// TODO: when a script writes a language from another, list it in `derived`; when pages show the
// game's own text from records, return those strings from `skip` (as
// endfield-wiki does for its own).

export default {
	derived: [],
	skip() {
		return [];
	},
};
