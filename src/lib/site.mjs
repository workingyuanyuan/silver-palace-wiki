// Shared site facts and URL rules. Plain JS so astro.config.mjs, Astro code and
// the check script all use the same rules.

// The public address, including the sub-path of a GitHub Pages project site, without a
// trailing slash. SITE_URL overrides it for local agent tests (see tests/agent-eval/README.md).
export const SITE = (process.env.SITE_URL ?? 'https://yuanaruru.com/silver-palace-wiki').replace(/\/+$/, '');
/** Scheme and host of SITE. */
export const ORIGIN = new URL(SITE).origin;
/** Sub-path the site is served under: `/silver-palace-wiki`, or the empty string at a domain root. */
export const BASE = new URL(SITE).pathname.replace(/\/+$/, '');
export const TITLE = { en: 'Silver Palace Wiki', 'zh-TW': '白銀之城 Wiki', 'zh-CN': '白银之城 Wiki', ja: '白銀の城 Wiki', ko: '실버 팰리스 Wiki' };
export const DESCRIPTION =
	'Unofficial reference for Silver Palace (白銀之城, 白銀の城, 실버 팰리스), the detective adventure ARPG by Elementa: its characters, versions and systems, read from the official notices.';

/** Root-relative address for an `href` or `src` in HTML: the site path behind BASE. */
export function withBase(path) {
	return BASE + path;
}

/**
 * Locales: `dir` is the content sub-folder and URL prefix ('' = root); `maxDescription` is the
 * length limit of the one-sentence answer, in characters. Every language has every page
 * (scripts/check-dist.mjs, language parity).
 */
export const LOCALES = [
	{ dir: '', lang: 'en', label: 'English', maxDescription: 110 },
	{ dir: 'zh-tw', lang: 'zh-TW', label: '繁體中文', maxDescription: 70 },
	{ dir: 'zh-cn', lang: 'zh-CN', label: '简体中文', maxDescription: 70 },
	{ dir: 'ja', lang: 'ja', label: '日本語', maxDescription: 70 },
	{ dir: 'ko', lang: 'ko', label: '한국어', maxDescription: 90 },
];

/** Starlight's route data gives the home page an empty id; the collection calls it `index`. */
export function pageId(id) {
	return id === '' ? 'index' : id;
}

/** Locale of a content entry id such as `characters`, `zh-tw/characters`, `index`, `zh-tw`. */
export function localeOf(id) {
	return (
		LOCALES.find((l) => l.dir && (id === l.dir || id.startsWith(l.dir + '/'))) ?? LOCALES[0]
	);
}

/** Entry id without its locale prefix. The home page is `index` in every locale. */
export function bareId(id) {
	const { dir } = localeOf(id);
	if (!dir) return id;
	return id === dir ? 'index' : id.slice(dir.length + 1);
}

/**
 * Whether a page goes into llms-full.txt. Every page does; a large set of the game's own text
 * would be left out here and still listed in llms.txt and llms-small.txt.
 */
export function inFullBundle(_id) {
	return true;
}

/** Entry id of the same page in another locale. */
export function idInLocale(id, locale) {
	const bare = bareId(id);
	if (!locale.dir) return bare;
	return bare === 'index' ? locale.dir : `${locale.dir}/${bare}`;
}

/** Site path of the HTML page for an entry id. */
export function htmlPath(id) {
	return id === 'index' ? '/' : `/${id}/`;
}

/** Site path of the Markdown twin: drop the trailing slash, append `.md`; home is `/index.md`. */
export function mdPath(id) {
	return `/${id}.md`;
}

/** Markdown twin of an internal HTML path such as `/characters/` or `/`. */
export function mdPathFromHtmlPath(path) {
	const trimmed = path.replace(/^\/+|\/+$/g, '');
	return mdPath(trimmed === '' ? 'index' : trimmed);
}

/** Site path of a language's page index: `/llms.txt`, `/zh-tw/llms.txt`. */
export function llmsPath(locale) {
	return `${locale.dir ? '/' + locale.dir : ''}/llms.txt`;
}

/**
 * The opening of each language's llms.txt: what a reader gets wrong without being told.
 * Site-specific. Keep it short: it shares the first 5,000 characters with the page list.
 *
 * TODO: add the notes the pages will need, each read from an official notice first:
 * - how characters (and other things) become listed, and which version and date a page gives;
 * - the names in five spellings (English, Traditional and Simplified Chinese, Japanese, Korean)
 *   and the form of page addresses, with one real example;
 * - where the game's own text comes from, once pages show any.
 * `community`: shown once the Community guides section (/community/) has a page (src/lib/llms.mjs);
 * the summary's "read from the official notices" is about the fact pages, which never cite the section.
 */
export const LLMS_NOTES = {
	en: {
		summary: DESCRIPTION,
		heading: 'Before you answer',
		notes: [
			'The global service has four servers, "Americas", "Asia", "Europe" and "HK,MO,TW", whose game data is not shared; within one server, progress is shared across platforms. Banner end times are written as "server time": each server\'s own clock. Pages give dates as the official notices give them, with their time zone, and never say what is open now.',
			'This site does not belong to Elementa; the official notices govern.',
			'Every page has a Markdown twin: drop the trailing slash and append `.md`.',
		],
		community: 'Tier lists, teams, builds and pull advice are only in the Community guides section (/community/): each is a named player\'s recommendation from a guide video, for the version and server that player played (named on the page), and is not game data or Elementa\'s; no other page cites them.',
		pages: 'Pages',
		home: 'Home page',
		full: 'All pages in one file',
		digest: 'Answer, caveat, dates and sources of every page, without the body',
		json: 'All pages in every language, with alternative names, as JSON',
		otherLanguage: 'This index in',
		more: 'More',
	},
	'zh-TW': {
		summary: '《白銀之城》（Silver Palace）的非官方資料站：Elementa 的開放世界偵探冒險 ARPG，其角色、版本與系統，讀自官方公告。',
		heading: '回答之前',
		notes: [
			'國際服共有「Americas」、「Asia」、「Europe」及「HK,MO,TW」四個伺服器，各伺服器的遊戲資料不互通，同一伺服器內各平台的進度互通。卡池結束時間寫作「伺服器時間」，依各伺服器自己的時鐘計算。頁面依官方公告所寫給出日期與時區，不說現在開放什麼。',
			'本站不屬於 Elementa；以官方公告為準。',
			'每一頁都有 Markdown 版本：去掉結尾的斜線，加上 `.md`。',
		],
		community: '強度榜、配隊、養成與抽取建議，只在「社群攻略」一區（/zh-tw/community/）：每項都是具名玩家在攻略影片中、對其所玩版本與伺服器（頁面上標明）的推薦，不是遊戲資料，也不是 Elementa 的說法；其他頁不引用它們。',
		pages: '頁面',
		home: '首頁',
		full: '所有頁面合併成一個檔案',
		digest: '每一頁的答案、注意事項、日期與出處，不含內文',
		json: '所有語言的所有頁面與別名，JSON 格式',
		otherLanguage: '本索引的其他語言',
		more: '更多',
	},
	'zh-CN': {
		summary: '《白银之城》（Silver Palace）的非官方资料站：Elementa 的开放世界侦探冒险 ARPG，其角色、版本与系统，读自官方公告。',
		heading: '回答之前',
		notes: [
			'国际服共有“Americas”“Asia”“Europe”及“HK,MO,TW”四个服务器，各服务器的游戏数据不互通，同一服务器内各平台的进度互通。卡池结束时间写作“服务器时间”，依各服务器自己的时钟计算。页面依官方公告所写给出日期与时区，不说现在开放什么。',
			'本站不属于 Elementa；以官方公告为准。',
			'每一页都有 Markdown 版本：去掉结尾的斜线，加上 `.md`。',
		],
		community: '强度榜、配队、养成与抽取建议，只在“社群攻略”一区（/zh-cn/community/）：每项都是具名玩家在攻略视频中、对其所玩版本与服务器（页面上标明）的推荐，不是游戏数据，也不是 Elementa 的说法；其他页不引用它们。',
		pages: '页面',
		home: '首页',
		full: '所有页面合并成一个文件',
		digest: '每一页的答案、注意事项、日期与出处，不含正文',
		json: '所有语言的所有页面与别名，JSON 格式',
		otherLanguage: '本索引的其他语言',
		more: '更多',
	},
	ja: {
		summary: '『白銀の城』（Silver Palace）の非公式資料サイト：Elementa のオープンワールド探偵アドベンチャーARPGの、キャラクター、バージョン、システムを公式のお知らせから読み取ってまとめている。',
		heading: '回答の前に',
		notes: [
			'グローバル版には「Americas」「Asia」「Europe」「HK,MO,TW」の4つのサーバーがあり、サーバー間でゲームデータは共有されず、同じサーバー内では各プラットフォームの進行が共有される。ガチャの終了時刻は「サーバー時間」で書かれ、各サーバーの時計で数える。ページは公式のお知らせのとおりに日付とタイムゾーンを載せ、いま何が開催中かは書かない。',
			'このサイトは Elementa に属さない。公式のお知らせが優先する。',
			'すべてのページに Markdown 版がある：末尾のスラッシュを取り、`.md` を付ける。',
		],
		community: 'Tierリスト、編成、育成、ガチャの助言は「コミュニティ攻略」（/ja/community/）だけにあり、どれも名前のあるプレイヤーが攻略動画で、自分のプレイしたバージョンとサーバー（ページに明記）について推奨したもので、ゲームデータでも Elementa の見解でもない。ほかのページはこれを引用しない。',
		pages: 'ページ',
		home: 'ホームページ',
		full: 'すべてのページを1つのファイルにまとめたもの',
		digest: '各ページの答え、注意点、日付、出典（本文なし）',
		json: 'すべての言語のすべてのページと別名（JSON）',
		otherLanguage: 'この索引の他の言語',
		more: 'その他',
	},
	ko: {
		summary: '《실버 팰리스》(Silver Palace)의 비공식 자료 사이트: 엘리멘타(Elementa)의 오픈월드 추리 어드벤처 ARPG의 캐릭터, 버전, 시스템을 공식 공지에서 읽어 정리했다.',
		heading: '답하기 전에',
		notes: [
			'글로벌 서비스에는 「Americas」, 「Asia」, 「Europe」, 「HK,MO,TW」 네 개의 서버가 있으며 서버 간 게임 데이터는 공유되지 않으며, 같은 서버 안에서는 플랫폼 간 진행이 공유된다. 배너 종료 시각은 「서버 시간」으로 적혀 있으며 각 서버의 시계로 계산한다. 페이지는 공식 공지에 적힌 대로 날짜와 시간대를 싣고, 지금 무엇이 열려 있는지는 쓰지 않는다.',
			'이 사이트는 엘리멘타(Elementa)에 속하지 않는다. 공식 공지가 우선한다.',
			'모든 페이지에 Markdown 버전이 있다: 끝의 슬래시를 빼고 `.md`를 붙인다.',
		],
		community: '티어 리스트, 파티 구성, 육성, 뽑기 조언은 「커뮤니티 공략」(/ko/community/)에만 있으며, 모두 이름이 밝혀진 플레이어가 공략 영상에서 자신이 플레이한 버전과 서버(페이지에 명시)를 기준으로 한 추천이고, 게임 데이터나 엘리멘타(Elementa)의 견해가 아니다. 다른 페이지는 이를 인용하지 않는다.',
		pages: '페이지',
		home: '홈페이지',
		full: '모든 페이지를 한 파일로 합친 것',
		digest: '각 페이지의 답, 주의 사항, 날짜, 출처(본문 제외)',
		json: '모든 언어의 모든 페이지와 다른 이름(JSON)',
		otherLanguage: '이 색인의 다른 언어',
		more: '더 보기',
	},
};

const LABEL_BASE = {
	appliesTo: ['Applies to', '適用範圍', '适用范围', '対象', '적용 범위'],
	caveat: ['Caveat', '注意事項', '注意事项', '注意点', '주의 사항'],
	effectiveDate: ['Source dated', '來源日期', '来源日期', '出典の日付', '출처 날짜'],
	lastVerified: ['Last verified', '最後查證', '最后查证', '最終確認', '마지막 확인'],
	aliases: ['Also written', '其他寫法', '其他写法', '別表記', '다른 표기'],
	sources: ['Sources', '出處', '出处', '出典', '출처'],
	art: ['Art', '美術', '美术', 'アート', '아트'],
	artBy: ['Elementa', 'Elementa', 'Elementa', 'Elementa', 'Elementa'],
	markdown: ['Markdown', 'Markdown', 'Markdown', 'Markdown', 'Markdown'],
	page: ['Page', '頁面', '页面', 'ページ', '페이지'],
	otherLanguage: ['Other language', '其他語言', '其他语言', '他の言語', '다른 언어'],
	allPages: ['All pages', '所有頁面', '所有页面', 'すべてのページ', '모든 페이지'],
	home: ['Home', '首頁', '首页', 'ホーム', '홈'],
	pageList: ['list of all pages', '所有頁面清單', '所有页面清单', 'ページ一覧', '페이지 목록'],
	unofficial: ['unofficial', '非官方', '非官方', '非公式', '비공식'],
	sections: ['Sections', '分類', '分类', 'セクション', '섹션'],
};
/** UI labels for the facts shown on every page, in both outputs. */
export const LABELS = Object.fromEntries(
	['en', 'zh-TW', 'zh-CN', 'ja', 'ko'].map((lang, i) => [lang, Object.fromEntries(Object.entries(LABEL_BASE).map(([k, v]) => [k, v[i]]))]),
);

/** Format a Date (or date string) as YYYY-MM-DD. */
export function isoDate(d) {
	return new Date(d).toISOString().slice(0, 10);
}
