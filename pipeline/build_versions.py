"""Write the version pages and the version list in every language from the records.

Usage: python3 -I pipeline/build_versions.py   (after pipeline/build_pages.py)

Reads records/versions.json, records/banners.json, records/characters.json, records/notices.json
and the notice titles in cache/news/; writes src/content/docs/[<lang>/]versions/ and
src/sidebar.json `versions`. Never edit those pages by hand.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_pages import LANGS, VERIFIED, bare, frontmatter, link, notice_title, notice_url, write  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def shift(hhmm, hours):
    """The launch time in another zone: the ja and ko editions give it in JST and KST (UTC+9)."""
    h, m = map(int, hhmm.split(':'))
    return f'{h + hours:02d}:{m:02d}'

T = {
    'en': {
        'list_title': 'Versions', 'list_desc': 'The versions of Silver Palace, from 1.0, released worldwide on 2026-12-14.',
        'list_caveat': 'Dates are UTC+8; banner periods are server time, which differs between the four servers.',
        'list_cols': ['Version', 'Release'], 'title': 'Version {v}',
        'desc': 'Version {v} is the launch version, released worldwide on {date}.',
        'caveat': 'Banner periods are server time, which differs between the four servers; the launch time is UTC+8.',
        'release': 'Release', 'rows': ['Date', 'Platforms', 'Servers', 'Progress'],
        'platforms': 'PC (official launcher, Epic Games Store), iOS, Android, PlayStation 5',
        'servers': 'Americas, Asia, Europe, HK/MO/TW; data is not shared between servers',
        'progress': 'Shared across platforms within one server',
        'chars': 'Character banners', 'motives': 'Motive banners',
        'cols': ['Banner', 'Kind', 'Limited 5★', 'Rate-up 4★', 'Period (server time)', 'Base / overall rate (incl. guarantees)', 'Guaranteed within'],
        'pulls': '{n} pulls', 'apply': 'Version {v}',
        'note': 'Each kind of limited banner keeps its own guarantee count, which carries over to the next banner of that kind. {c} is not added to {sc}, nor {m} to {sm}.',
        'period': 'Server launch – {end}', 'launch': '{date} {time} (UTC+8)',
    },
    'zh-TW': {
        'list_title': '版本列表', 'list_desc': '《白銀之城》的版本，自 2026-12-14 全球公測的 1.0 起。',
        'list_caveat': '日期為 UTC+8；卡池期間為伺服器時間，四個伺服器各不相同。',
        'list_cols': ['版本', '上線日期'], 'title': '{v} 版本',
        'desc': '{v} 版本是上線時的版本，{date} 全球公測。',
        'caveat': '卡池期間為伺服器時間，四個伺服器各不相同；開服時間為 UTC+8。',
        'release': '上線', 'rows': ['日期', '平台', '伺服器', '進度'],
        'platforms': 'PC（官方啟動器、Epic Games Store）、iOS、Android、PlayStation 5',
        'servers': 'Americas、Asia、Europe、HK,MO,TW；各伺服器資料不互通',
        'progress': '同一伺服器內各平台互通',
        'chars': '角色卡池', 'motives': '動機卡池',
        'cols': ['卡池', '類型', '限定五星', '機率提升四星', '期間（伺服器時間）', '基礎／綜合機率（含保底）', '保底'],
        'pulls': '{n} 次內', 'apply': '{v} 版本',
        'note': '每種限定卡池各自累計保底，次數延續到同類型的下一個卡池。{c}不會加入{sc}，{m}不會加入{sm}。',
        'period': '伺服器開放後至 {end}', 'launch': '{date} {time}（UTC+8）',
    },
    'zh-CN': {
        'list_title': '版本列表', 'list_desc': '《白银之城》的版本，自 2026-12-14 全球公测的 1.0 起。',
        'list_caveat': '日期为 UTC+8；卡池期间为服务器时间，四个服务器各不相同。',
        'list_cols': ['版本', '上线日期'], 'title': '{v} 版本',
        'desc': '{v} 版本是上线时的版本，{date} 全球公测。',
        'caveat': '卡池期间为服务器时间，四个服务器各不相同；开服时间为 UTC+8。',
        'release': '上线', 'rows': ['日期', '平台', '服务器', '进度'],
        'platforms': 'PC（官方启动器、Epic Games Store）、iOS、Android、PlayStation 5',
        'servers': 'Americas、Asia、Europe、HK,MO,TW；各服务器数据不互通',
        'progress': '同一服务器内各平台互通',
        'chars': '角色卡池', 'motives': '动机卡池',
        'cols': ['卡池', '类型', '限定5星', '概率提升4星', '期间（服务器时间）', '基础／综合概率（含保底）', '保底'],
        'pulls': '{n} 次内', 'apply': '{v} 版本',
        'note': '每种限定卡池各自累计保底，次数继承到同类型的下一个卡池。{c}不会加入{sc}，{m}不会加入{sm}。',
        'period': '服务器开放后 ~ {end}', 'launch': '{date} {time}（UTC+8）',
    },
    'ja': {
        'list_title': 'バージョン一覧', 'list_desc': '『白銀の城』のバージョン。2026-12-14に全世界で配信開始した1.0から。',
        'list_caveat': 'ガチャの期間はサーバー時間で、4つのサーバーごとに異なる。',
        'list_cols': ['バージョン', 'リリース日'], 'title': 'バージョン{v}',
        'desc': 'バージョン{v}はリリース時のバージョンで、{date}に全世界で配信開始。',
        'caveat': 'ガチャの期間はサーバー時間で、4つのサーバーで異なる。リリース時刻は日本時間（JST）。',
        'release': 'リリース', 'rows': ['日付', 'プラットフォーム', 'サーバー', '進行状況'],
        'platforms': 'PC（公式ランチャー、Epic Games Store）、iOS、Android、PlayStation 5',
        'servers': 'Americas、Asia、Europe、HK,MO,TW。サーバー間でデータは共有されない',
        'progress': '同じサーバー内ならプラットフォーム間で共有',
        'chars': 'キャラクターガチャ', 'motives': 'モーティヴガチャ',
        'cols': ['ガチャ', '種類', '限定★5', 'ピックアップ★4', '期間（サーバー時間）', '基本／総合出現率（確定獲得を含む）', '確定'],
        'pulls': '{n}回以内', 'apply': 'バージョン{v}',
        'note': '限定ガチャの確定獲得カウントは種類ごとに数えられ、同じ種類の次のガチャに引き継がれる。{c}は{sc}に、{m}は{sm}に追加されない。',
        'period': 'サーバーオープン後 ~ {end}', 'launch': '{date} {time}（JST）', 'shift': 1,
    },
    'ko': {
        'list_title': '버전 목록', 'list_desc': '〈실버 팰리스〉의 버전. 2026-12-14에 글로벌 정식 출시된 1.0부터.',
        'list_caveat': '공연과 독백의 기간은 서버 시간이며 네 서버마다 다르다.',
        'list_cols': ['버전', '출시일'], 'title': '{v} 버전',
        'desc': '{v} 버전은 출시 당시의 버전으로, {date}에 글로벌 정식 출시되었다.',
        'caveat': '공연과 독백의 기간은 서버 시간으로 네 서버마다 다르다. 출시 시각은 한국 시간(KST)이다.',
        'release': '출시', 'rows': ['날짜', '플랫폼', '서버', '진행 데이터'],
        'platforms': 'PC(공식 런처, Epic Games Store), iOS, Android, PlayStation 5',
        'servers': 'Americas, Asia, Europe, HK,MO,TW. 서버 간 데이터는 공유되지 않음',
        'progress': '같은 서버 안에서는 플랫폼 간 공유',
        'chars': '캐릭터 공연', 'motives': '동기 독백',
        'cols': ['뽑기', '종류', '한정 5성', '확률 UP 4성', '기간(서버 시간)', '기본 / 종합 확률(확정 획득 포함)', '확정'],
        'pulls': '{n}회 이내', 'apply': '{v} 버전',
        'note': '한정 공연과 한정 독백의 확정 획득 카운트는 종류별로 따로 세며, 같은 종류의 다음 공연·독백에 계승된다. {c}은(는) {sc}에, {m}은(는) {sm}에 추가되지 않는다.',
        'period': '서버 오픈 후 ~ {end}', 'launch': '{date} {time} (KST)', 'shift': 1,
    },
}


def main():
    versions = json.loads((ROOT / 'records' / 'versions.json').read_text())
    banners = json.loads((ROOT / 'records' / 'banners.json').read_text())
    chars = {r['slug']: r for r in json.loads((ROOT / 'records' / 'characters.json').read_text())}
    for lang, t in T.items():
        rows = []
        for v in versions:
            rows.append(f"| [{v['version']}]({link(lang, 'versions/' + v['slug'])}) | {v['date']} |")
        faq_url, faq_date = notice_url('launch-faq', lang)
        faq = (f"{notice_title('launch-faq', lang)} ({faq_date})", faq_url)
        write(lang, 'versions/index', frontmatter(title=t['list_title'], description=t['list_desc'], appliesTo=t['apply'].format(v=versions[-1]['version']),
                                                  caveat=t['list_caveat'], lastVerified=VERIFIED, sources=[faq])
              + f"\n| {' | '.join(t['list_cols'])} |\n| --- | --- |\n" + '\n'.join(rows) + '\n')
        for v in versions:
            sources = [faq]
            w_url, w_date = notice_url('warrant-1', lang)
            sources.append((f"{notice_title('warrant-1', lang)} ({w_date})", w_url))
            body = [f"## {t['release']}\n", f"| {t['rows'][0]} | {t['launch'].format(date=v['date'], time=shift(v['time'], t.get('shift', 0)))} |", '| --- | --- |',
                    f"| {t['rows'][1]} | {t['platforms']} |", f"| {t['rows'][2]} | {t['servers']} |", f"| {t['rows'][3]} | {t['progress']} |"]
            for key, label in (('characters', 'chars'), ('motives', 'motives')):
                body += [f"\n## {t[label]}\n", '| ' + ' | '.join(t['cols']) + ' |', '| ' + ' | '.join(['---'] * len(t['cols'])) + ' |']
                for b in banners[key]:
                    if key == 'characters':
                        top = f"[{bare(chars[b['limited']]['name'][lang])}]({link(lang, 'characters/' + b['limited'])})"
                        ups = '、'.join if lang in ('zh-TW', 'zh-CN', 'ja') else ', '.join
                        up = ups(f"[{bare(chars[s]['name'][lang])}]({link(lang, 'characters/' + s)})" for s in b['rateUp'])
                    else:
                        top = f"「{b['limited'][lang]}」"
                        sep = '、' if lang in ('zh-TW', 'zh-CN', 'ja') else ', '
                        up = sep.join(f'「{x}」' for x in b['rateUp'][lang])
                    body.append(f"| 「{b['name'][lang]}」 | 「{b['kind'][lang]}」 | {top} | {up} | {t['period'].format(end=b['end'])} | {b['baseRate']} / {b['combinedRate']} | {t['pulls'].format(n=b['guarantee'])} |")
                    url, date = notice_url(b['notice'], lang)
                    sources.append((f"{notice_title(b['notice'], lang)} ({date})", url))
            cb, mb = banners['characters'][0], banners['motives'][0]
            body.append('\n' + t['note'].format(c=f"「{bare(chars[cb['limited']]['name'][lang])}」", sc=f"「{banners['standard'][lang]}」",
                                                 m=f"「{mb['limited'][lang]}」", sm=f"「{mb['standard'][lang]}」"))
            write(lang, f"versions/{v['slug']}", frontmatter(title=t['title'].format(v=v['version']), description=t['desc'].format(v=v['version'], date=v['date']),
                                                             appliesTo=t['apply'].format(v=v['version']), caveat=t['caveat'], lastVerified=VERIFIED, sources=sources)
                  + '\n' + '\n'.join(body) + '\n')
    side = json.loads((ROOT / 'src' / 'sidebar.json').read_text())
    side['versions'] = [v['slug'] for v in versions]
    (ROOT / 'src' / 'sidebar.json').write_text(json.dumps(side, indent=1) + '\n')
    print(f'{len(versions)} version pages in {len(T)} languages')


if __name__ == '__main__':
    main()
