"""Write the character pages and the character list in every language from the records.

Usage: python3 -I pipeline/build_pages.py   (after pipeline/build_records.py)

Reads records/characters.json, records/terms.json, records/notices.json, records/banners.json
and cache/art/; writes src/content/docs/[<lang>/]characters/, public/art/characters/<slug>.webp
and src/sidebar.json `characters`. Never edit those pages by hand: change a record or a
template (T) and run this again.

Game text (quote, introduction) is shown as the official site gives it in each language,
in a blockquote, never rewritten (owner, 2026-12-14).
"""
import json
import pathlib
import string
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_gametext import inline, quoted  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / 'src' / 'content' / 'docs'
SITE = 'https://silverpalace.elementagames.com'
LAB = 'https://github.com/{repo}/blob/{commit}/{path}/release-roster.json'
LANGS = {'en': ('', 'en-us'), 'zh-TW': ('zh-tw', 'zh-tw'), 'zh-CN': ('zh-cn', 'zh-cn'), 'ja': ('ja', 'ja-jp'), 'ko': ('ko', 'ko-kr')}
VERIFIED = '2026-12-14'  # the character list
VERIFIED_PAGE = '2026-12-15'  # a character page: its skills and 本性 read 2026-12-15
SLOTS = ('普攻', '技能', '绝技', '奇袭技')

T = {
    'en': {
        'cls': 'Class', 'skills': 'Skills', 'skill_cols': ['Slot', 'Name'], 'dupe_cols': ['本性', 'Name', 'Effect'],
        'caveat_text': 'The skill and 本性 text is quoted from game client version 1.0.0.25.',
        'fn_sp': 'Game client text of version 1.0.0.25, as sp.csxylic.com publishes it', 'src_sp': 'sp.csxylic.com, {name}',
        'list_title': 'Characters', 'list_desc': 'The {n} playable characters of Silver Palace at version 1.0, {f} of them 5-star.',
        'list_caveat': 'The Detective is the protagonist; the official roster shows it twice, with two epithets and two figures.',
        'cols': ['Character', 'Occupation', 'Rarity', 'Element'], 'stars': '{r}★',
        'desc': '{name} is a {r}-star {el} character.', 'desc_t': '{name} is a {r}-star {el} character whose occupation is {title}.',
        'profile': 'Profile', 'rows': ['Name', 'Occupation', 'Epithet', 'Rarity', 'Element'], 'forms': 'Epithets',
        'obtain': 'How to obtain', 'intro': 'Introduction',
        'lim': 'Limited 5-star character of the banner {b}, from server launch to {end} (server time); it is not added to {std}.',
        'up': 'Rate-up 4-star character of the banner {b}, from server launch to {end} (server time).',
        'fn': 'Game data of version 1.0.0.25, as the Silver Palace Lab repository publishes it',
        'src_ui': 'Official site, Characters (text table)', 'src_lab': 'AmicBeam/silver_palace_lab, release-roster.json',
        'applies': 'Version 1.0',
    },
    'zh-TW': {
        'cls': '身分', 'skills': '技能組', 'skill_cols': ['類型', '名稱'], 'dupe_cols': ['本性', '名稱', '效果'],
        'caveat_text': '技能與本性的文字引自 1.0.0.25 版遊戲用戶端。',
        'fn_sp': '1.0.0.25 版遊戲用戶端文字，由 sp.csxylic.com 公開', 'src_sp': 'sp.csxylic.com：{name}',
        'list_title': '角色列表', 'list_desc': '《白銀之城》1.0 版本的 {n} 名可操作角色，其中 {f} 名為五星。',
        'list_caveat': '偵探是主角，官方角色名單列出兩次，各有稱號與立繪。',
        'cols': ['角色', '職業', '稀有度', '屬性'], 'stars': '{r}★',
        'desc': '「{name}」是{rz}星{el}屬性角色。', 'desc_t': '「{name}」是{rz}星{el}屬性角色，職業為{title}。',
        'profile': '基本資料', 'rows': ['名稱', '職業', '稱號', '稀有度', '屬性'], 'forms': '稱號',
        'obtain': '取得方式', 'intro': '介紹',
        'lim': '卡池{b}的限定五星角色，伺服器開放後至 {end}（伺服器時間）；不會加入{std}。',
        'up': '卡池{b}的機率提升四星角色，伺服器開放後至 {end}（伺服器時間）。',
        'fn': '1.0.0.25 版遊戲資料，由 Silver Palace Lab 儲存庫公開',
        'src_ui': '官方網站：角色介紹（文字表）', 'src_lab': 'AmicBeam/silver_palace_lab：release-roster.json',
        'applies': '1.0 版本',
    },
    'zh-CN': {
        'cls': '身份', 'skills': '技能组', 'skill_cols': ['类型', '名称'], 'dupe_cols': ['本性', '名称', '效果'],
        'caveat_text': '技能与本性的文字引自 1.0.0.25 版游戏客户端。',
        'fn_sp': '', 'src_sp': '',
        'list_title': '角色列表', 'list_desc': '《白银之城》1.0 版本的 {n} 名可操作角色，其中 {f} 名为五星。',
        'list_caveat': '侦探是主角，官方角色名单列出两次，各有称号与立绘。',
        'cols': ['角色', '职业', '稀有度', '属性'], 'stars': '{r}★',
        'desc': '「{name}」是{rz}星{el}属性角色。', 'desc_t': '「{name}」是{rz}星{el}属性角色，职业为{title}。',
        'profile': '基本资料', 'rows': ['名称', '职业', '称号', '稀有度', '属性'], 'forms': '称号',
        'obtain': '获取方式', 'intro': '介绍',
        'lim': '卡池{b}的限定5星角色，服务器开放后至 {end}（服务器时间）；不会加入{std}。',
        'up': '卡池{b}的概率提升4星角色，服务器开放后至 {end}（服务器时间）。',
        'fn': '1.0.0.25 版游戏数据，由 Silver Palace Lab 仓库公开',
        'src_ui': '官方网站：角色介绍（文字表）', 'src_lab': 'AmicBeam/silver_palace_lab：release-roster.json',
        'applies': '1.0 版本',
    },
    'ja': {
        'cls': 'クラス', 'skills': 'スキル一覧', 'skill_cols': ['種類', '名前'], 'dupe_cols': ['本性', '名前', '効果'],
        'caveat_text': 'スキルと本性のテキストはゲームクライアント1.0.0.25版のもの。',
        'fn_sp': 'バージョン1.0.0.25のゲームクライアントのテキスト（sp.csxylic.com が公開）', 'src_sp': 'sp.csxylic.com：{name}',
        'list_title': 'キャラクター一覧', 'list_desc': '『白銀の城』バージョン1.0の操作キャラクター{n}人。うち★5は{f}人。',
        'list_caveat': '探偵は主人公で、公式のキャラクター一覧には二つ名と立ち絵の異なる2項目として載っている。',
        'cols': ['キャラクター', '職業', 'レアリティ', '属性'], 'stars': '★{r}',
        'desc': '「{name}」は★{r}・{el}属性のキャラクター。', 'desc_t': '「{name}」は★{r}・{el}属性のキャラクターで、職業は{title}。',
        'profile': 'プロフィール', 'rows': ['名前', '職業', '二つ名', 'レアリティ', '属性'], 'forms': '二つ名',
        'obtain': '入手方法', 'intro': '紹介',
        'lim': 'ガチャ{b}の限定★5キャラクター。サーバーオープン後から {end}（サーバー時間）まで。{std}には追加されない。',
        'up': 'ガチャ{b}のピックアップ★4キャラクター。サーバーオープン後から {end}（サーバー時間）まで。',
        'fn': 'バージョン1.0.0.25のゲームデータ（Silver Palace Lab リポジトリが公開）',
        'src_ui': '公式サイト：キャラクター紹介（テキスト表）', 'src_lab': 'AmicBeam/silver_palace_lab：release-roster.json',
        'applies': 'バージョン1.0',
    },
    'ko': {
        'cls': '클래스', 'skills': '스킬 목록', 'skill_cols': ['종류', '이름'], 'dupe_cols': ['本性', '이름', '효과'],
        'caveat_text': '스킬과 本性 텍스트는 게임 클라이언트 1.0.0.25 버전의 것이다.',
        'fn_sp': '1.0.0.25 버전 게임 클라이언트 텍스트(sp.csxylic.com 공개)', 'src_sp': 'sp.csxylic.com: {name}',
        'list_title': '캐릭터 목록', 'list_desc': '〈실버 팰리스〉 1.0 버전의 조작 가능 캐릭터 {n}명. 그중 5성은 {f}명.',
        'list_caveat': '탐정은 주인공이며, 공식 캐릭터 목록에는 칭호와 일러스트가 다른 두 항목으로 실려 있다.',
        'cols': ['캐릭터', '직업', '등급', '속성'], 'stars': '{r}성',
        'desc': '「{name}」은(는) {r}성 {el} 속성 캐릭터다.', 'desc_t': '「{name}」은(는) {r}성 {el} 속성 캐릭터이며, 직업은 {title}이다.',
        'profile': '프로필', 'rows': ['이름', '직업', '칭호', '등급', '속성'], 'forms': '칭호',
        'obtain': '획득 방법', 'intro': '소개',
        'lim': '공연 {b}의 한정 5성 캐릭터. 서버 오픈 후부터 {end}(서버 시간)까지. {std}에는 추가되지 않는다.',
        'up': '공연 {b}의 확률 UP 4성 캐릭터. 서버 오픈 후부터 {end}(서버 시간)까지.',
        'fn': '1.0.0.25 버전 게임 데이터(Silver Palace Lab 저장소 공개)',
        'src_ui': '공식 사이트: 캐릭터 소개(텍스트 표)', 'src_lab': 'AmicBeam/silver_palace_lab: release-roster.json',
        'applies': '1.0 버전',
    },
}
ZH_NUM = {4: '四', 5: '五'}


def yq(s):
    return json.dumps(s, ensure_ascii=False)


def bare(name):
    return name.strip('『』“”"\'')


def notice_url(key, lang):
    n = json.loads((ROOT / 'records' / 'notices.json').read_text())[key]
    return f'{SITE}/{LANGS[lang][1]}/newsDetail?id={n[LANGS[lang][1]]}', n['date']


def notice_title(key, lang):
    n = json.loads((ROOT / 'records' / 'notices.json').read_text())[key]
    d = json.loads((ROOT / 'cache' / 'news' / LANGS[lang][1] / f'{n[LANGS[lang][1]]}.json').read_text())['data']
    return d['title']


def link(lang, path):
    d = LANGS[lang][0]
    return f'/{d}/{path}/' if d else f'/{path}/'


def frontmatter(**kw):
    out = ['---']
    for k, v in kw.items():
        if v is None:
            continue
        if isinstance(v, list):
            out.append(f'{k}:')
            for item in v:
                out.append(f'  - title: {yq(item[0])}')
                out.append(f'    url: {item[1]}')
        else:
            out.append(f'{k}: {v if k == "lastVerified" else yq(v)}')
    out.append('---')
    return '\n'.join(out) + '\n'


def write(lang, path, text):
    f = DOCS / LANGS[lang][0] / f'{path}.md'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)


def art(rec):
    out = ROOT / 'public' / 'art' / 'characters'
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for i, form in enumerate(rec['forms']):
        name = f"{rec['slug']}{'-' + str(i + 1) if len(rec['forms']) > 1 else ''}.webp"
        target = out / name
        if not target.exists():
            subprocess.run(['magick', str(ROOT / 'cache' / 'art' / 'raw' / form['art']['file']), '-resize', '560x', '-quality', '86', str(target)], check=True)
        files.append((name, form['art']['url']))
    return files


def main():
    recs = json.loads((ROOT / 'records' / 'characters.json').read_text())
    terms = json.loads((ROOT / 'records' / 'terms.json').read_text())['element']
    banners = json.loads((ROOT / 'records' / 'banners.json').read_text())
    pins = json.loads((ROOT / 'records' / 'pins.json').read_text())['lab']
    lab_url = LAB.format(**pins)
    gametext = json.loads((ROOT / 'records' / 'gametext.json').read_text())
    hand = json.loads((ROOT / 'records' / 'community-names.json').read_text())
    form_of = {k: v for k, v in hand['detective_forms'].items() if not k.startswith('_')}
    for lang, t in T.items():
        lab_src = (t['src_lab'], lab_url)
        ui_src = (t['src_ui'], f'{SITE}/{LANGS[lang][1]}/roles')
        rows = []
        for r in recs:
            name = bare(r['name'][lang])
            el = terms[r['element']][lang]
            rows.append(f"| [{name}]({link(lang, 'characters/' + r['slug'])}) | {r['title'][lang] or '—'} | {t['stars'].format(r=r['rarity'])} | {el} |")
        body = (frontmatter(title=t['list_title'], description=t['list_desc'].format(n=len(recs), f=sum(r['rarity'] == 5 for r in recs)), appliesTo=t['applies'],
                            caveat=t['list_caveat'], lastVerified=VERIFIED, sources=[ui_src, lab_src])
                + f"\n| {' | '.join(t['cols'][:3])} | {t['cols'][3]}[^1] |\n| --- | --- | --- | --- |\n" + '\n'.join(rows)
                + f"\n\n[^1]: {t['fn']}: [release-roster.json]({lab_url})\n")
        write(lang, 'characters/index', body)
        for r in recs:
            files = art(r)
            name, title = bare(r['name'][lang]), r['title'][lang]
            el = terms[r['element']][lang]
            rz = ZH_NUM.get(r['rarity'], str(r['rarity']))
            desc = (t['desc_t'] if title else t['desc']).format(name=name, r=r['rarity'], rz=rz, el=el, title=title)
            sources = [ui_src, lab_src]
            obtain = []
            for b in banners['characters']:
                if r['slug'] == b['limited']:
                    obtain.append(t['lim'].format(b=f"「{b['name'][lang]}」", end=b['end'], std=f"「{banners['standard'][lang]}」"))
                elif r['slug'] in b['rateUp']:
                    obtain.append(t['up'].format(b=f"「{b['name'][lang]}」", end=b['end']))
                else:
                    continue
                url, date = notice_url(b['notice'], lang)
                sources.append((f"{notice_title(b['notice'], lang)} ({date})", url))
            lines = []
            for name_file, _ in files:
                lines.append(f'![{name}](/art/characters/{name_file})')
            lines.append('')
            lines.append(f"## {t['profile']}\n")
            lines.append(f'| {t["rows"][0]} | {r["name"][lang]} |\n| --- | --- |')
            if title:
                lines.append(f'| {t["rows"][1]} | {title} |')
            if len(r['forms']) > 1:
                lines.append(f'| {t["forms"]} | ' + ' / '.join(f"「{f['epithet'][lang]}」" for f in r['forms']) + ' |')
            else:
                lines.append(f"| {t['rows'][2]} | 「{r['forms'][0]['epithet'][lang]}」 |")
            lines.append(f"| {t['rows'][3]} | {t['stars'].format(r=r['rarity'])} |")
            g = gametext['characters'][r['slug']]
            # Game text: zh-CN from the game data ([^1]); the other languages from sp.csxylic.com, one note per page.
            # The Detective's forms share their skills; their 本性 get a table each only where they differ.
            shown = g['forms'] if any(f['dupes'] != g['forms'][0]['dupes'] for f in g['forms']) else g['forms'][:1]
            notes = {}
            if lang != 'zh-CN':
                for f in shown:
                    i = g['ids'].index(f['id'])
                    label = name if len(shown) == 1 else f"{name} ({r['forms'][form_of[f['id']]]['epithet'][lang]})"
                    notes[f['id']] = (len(notes) + 2, label, g['sp'][i])
                    sources.append((t['src_sp'].format(name=label), g['sp'][i]))
            fn = lambda rid: f"[^{notes[rid][0]}]" if rid in notes else '[^1]'  # noqa: E731
            lines.append(f"| {t['rows'][4]} | {el}[^1] |")
            lines.append(f"| {t['cls']} | {gametext['professions'][g['profession']][lang]}{fn(g['ids'][0])} |")
            if obtain:
                lines.append(f"\n## {t['obtain']}\n")
                lines += [f'- {o}' for o in obtain]
            lines.append(f"\n## {t['intro']}\n")
            lines += [f'> {q}' for q in r['quote'][lang].split('\n') if q.strip()] + ['>']
            for para in r['intro'][lang].split('\n'):
                lines.append(f'> {para}' if para.strip() else '>')
            slot_label = {k: (string.capwords(hand['words'][k][lang]) if lang == 'en' else hand['words'][k][lang]) for k in SLOTS}
            lines.append(f"\n## {t['skills']}\n")
            lines.append(f"| {t['skill_cols'][0]} | {t['skill_cols'][1]}{fn(g['ids'][0])} |\n| --- | --- |")
            for sk in g['skills']:
                lines.append(f"| {slot_label[sk['slot']]} | 「{inline(sk['name'][lang])}」 |")
            for sk in g['skills']:
                lines.append(f"\n### {slot_label[sk['slot']]}\n")
                lines.append(quoted(sk['text'][lang]))
            lines.append('\n## 本性\n')
            for f in shown:
                if len(shown) > 1:
                    lines.append(f"### {r['forms'][form_of[f['id']]]['epithet'][lang]}\n")
                c = t['dupe_cols']
                lines.append(f"| {c[0]} | {c[1]}{fn(f['id'])} | {c[2]} |\n| --- | --- | --- |")
                for d in f['dupes']:
                    lines.append(f"| {d['level']} | 「{inline(d['name'][lang])}」 | 「{inline(d['text'][lang])}」 |")
                lines.append('')
            lines.append(f"[^1]: {t['fn']}: [release-roster.json]({lab_url})")
            for n, label, url in notes.values():
                lines.append(f"[^{n}]: {t['fn_sp']}: [{label}]({url})")
            fm = frontmatter(title=name, description=desc, appliesTo=t['applies'], caveat=t['caveat_text'],
                             lastVerified=VERIFIED_PAGE, sources=sources)
            art_fm = (f'art:\n  - title: {yq(t["src_ui"])}\n    url: {SITE}/{LANGS[lang][1]}/roles\n'
                      + ''.join(f'  - title: {yq(n)}\n    url: {u}\n' for n, u in files))
            fm = fm[:-4] + art_fm + '---\n'
            write(lang, f"characters/{r['slug']}", fm + '\n' + '\n'.join(lines) + '\n')
    side = json.loads((ROOT / 'src' / 'sidebar.json').read_text()) if (ROOT / 'src' / 'sidebar.json').exists() else {}
    side['characters'] = [r['slug'] for r in recs]
    (ROOT / 'src' / 'sidebar.json').write_text(json.dumps(side, indent=1) + '\n')
    print(f'{len(recs)} character pages in {len(T)} languages')


if __name__ == '__main__':
    main()
