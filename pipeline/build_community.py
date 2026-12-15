"""Write the community section (社群攻略, /community/) from records/community/, in every language.

  python3 -I pipeline/build_community.py                    # every page of the section
  python3 -I pipeline/build_community.py --records DIR      # the same from DIR/sources.json and DIR/claims.json
  python3 -I pipeline/build_community.py --check FILE|DIR [--sources FILE]
                                                            # validate drafts; writes nothing

Pages: community/index, community/tier-list (every `tier` claim), community/beginner (claims whose
subject is `beginner`) and community/<character slug> for a character with a claim other than
`tier`. No teams page: a main damage dealer's teams go on its page, general early teams on the
beginner page (owner, 2026-12-14). Also writes src/community-guides.json (the sidebar,
astro.config.mjs) and keeps one row linking /community/ in each hand-written home page; with no
guide in the records, the section has no page, the file is `[]` and the home rows go.

Records (format: the `_about` of each file and the record spec in pipeline/README.md):
records/community/sources.json, one record per guide video; records/community/claims.json, one
record per claim, with the second of the video (`at`) or the creator's comment (`reply`) it rests
on. Claims carry en, zh-tw, ja and ko sentences; zh-cn is zh-tw converted by OpenCC tw2s with its
placeholders kept (agent). Without the opencc module the script runs itself again under
`uv run --with opencc-python-reimplemented`.

Placeholders, each a Simplified name of the pinned game data (records/pins.json):
{chr:X} release-roster `name` (雾宁 and 海基 are the Detective's two forms, shown with that form's
epithet), {motive:X}, {suit:X}, {catalyst:X} (release-motives/-suits/-catalysts `name`), {el:X}
(records/terms.json), {dupe:n}, {term:X} (records/community-names.json `words`). Characters come from records/characters.json in each language;
Motives, suits and catalysts by the client's name in each language (records/gametext.json, from
sp.csxylic.com; owner, 2026-12-15), else records/community-names.json where a notice gives an
official name, otherwise the Simplified name in en, ja and ko and its s2tw conversion in zh-tw
(owner, 2026-12-14). The data names are kept in records/community-terms.json, which this script
writes whenever cache/lab/ holds the data, so that a clone without cache/ builds the same pages.
In Korean, a particle right after a placeholder (은/는, 이/가, 을/를, 과/와, 으로/로) is set to fit.

What is shown (../COMMUNITY.md): each page only the newest game version among its claims; of one
creator's several guides on one subject and topic, the newest (by `published`), older claims
staying in the records; a topic the newest does not cover still shows the older guide's claims. A
whole tier list counts as one topic. Each h2 section links each source once, at its first mention;
rows follow the character list (records/characters.json), never a rank, and a creator's claims
follow the second they rest on. A comparison of tier lists needs two independent creators
(sources with the same `group`, or else the same `creator`, count as one).
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'src' / 'content' / 'docs'
RECORDS = ROOT / 'records'
REC = RECORDS / 'community'
LAB = ROOT / 'cache' / 'lab'
TERMS = RECORDS / 'community-terms.json'
NAMES = RECORDS / 'community-names.json'
GAMETEXT = RECORDS / 'gametext.json'

LANGS = ('en', 'zh-tw', 'zh-cn', 'ja', 'ko')
TEXT_LANGS = ('en', 'zh-tw', 'ja', 'ko')  # the languages a claim is written in; zh-cn is converted
REC_LANG = {'en': 'en', 'zh-tw': 'zh-TW', 'zh-cn': 'zh-CN', 'ja': 'ja', 'ko': 'ko'}
PREFIX = {'en': '', 'zh-tw': 'zh-tw/', 'zh-cn': 'zh-cn/', 'ja': 'ja/', 'ko': 'ko/'}
DESC_MAX = {'en': 110, 'zh-tw': 70, 'zh-cn': 70, 'ja': 70, 'ko': 90}  # src/lib/site.mjs LOCALES
# Global launch, as the launch FAQ notice (records/notices.json launch-faq) and the home pages give it.
LAUNCH_DATE = '2026-12-14'
LAUNCH = {'en': '2026-12-14 11:00 (UTC+8)', 'zh-tw': '2026-12-14 11:00（UTC+8）', 'zh-cn': '2026-12-14 11:00（UTC+8）',
          'ja': '2026-12-14 12:00（JST）', 'ko': '2026-12-14 12:00 (KST)'}
TOPIC_PAGES = ('tier-list', 'beginner')
TOPICS = ('role', 'pulls', 'build', 'gear', 'teams', 'play')  # the h2 parts of a guide page, in order
KINDS = ('tier', 'tip', 'reason', 'pull', 'gain', 'team', 'rotation', 'build')
SERVERS = ('cn', 'global', 'preview', 'unknown')
PLATFORMS = ('Bilibili',)
TEXT_KEYS = ('text', 'value', 'cond', 'label', 'note', 'basis', 'variant')  # a claim's language objects
PH = re.compile(r'\{(chr|motive|suit|catalyst|el|dupe|term):([^{}]+)\}')
# A Korean particle after a placeholder, alone or in the pair form a writer uses when unsure (이(가)).
JOSA = r'(은\(는\)|는\(은\)|이\(가\)|가\(이\)|을\(를\)|를\(을\)|과\(와\)|와\(과\)|\(으\)로|은|는|이|가|을|를|과|와|으로|로)(?![가-힣])'
KO_JOSA = {p: pair for pair in (('은', '는'), ('이', '가'), ('을', '를'), ('과', '와')) for p in pair}
# The final consonant of a digit read in Sino-Korean (영 일 이 삼 사 오 육 칠 팔 구): 0 none, 8 ㄹ, else some.
KO_DIGIT_JONG = {'0': 21, '1': 8, '2': 0, '3': 16, '4': 0, '5': 0, '6': 1, '7': 8, '8': 8, '9': 0}
# The fields each kind of claim may have (community spec, draft 2); `part` with `at` for the second part of a video on.
COMMON = {'source', 'subject', 'kind', 'at', 'part', 'reply'}
FIELDS = {
    'tier': {'value', 'cond', 'group', 'form'},
    'tip': {'topic', 'text'}, 'reason': {'topic', 'text'}, 'pull': {'text'},
    'gain': {'item', 'value', 'cond', 'basis'},
    'team': {'key', 'label', 'members', 'note'},
    'rotation': {'team', 'variant', 'steps', 'note'},
    'build': {'motive', 'suit', 'catalyst', 'stats', 'revelation', 'skills', 'dupes', 'note'},
}
VOC = [('影片', '视频'), ('伺服器', '服务器'), ('機率', '概率')]  # Taiwan wording -> mainland, before tw2s
GAME = {'en': 'Silver Palace', 'zh-tw': '《白銀之城》', 'zh-cn': '《白银之城》', 'ja': '『白銀の城』', 'ko': '〈실버 팰리스〉'}

T = {
    'en': dict(
        lead=', ',
        by_char='Tiers by character', notes='Notes on the lists',
        section='Community guides', guides='Guides', videos='Guide videos', sep=', ', or_=' or ', paren='{a} ({b})', colon=': ',
        creator='Creator', video='Guide', published='Published', server='Server', version='Version', pages='Pages', character='Character',
        element='Element', tier='Tier', scale='Tiers, best first', conditions='Conditions', note='Note', item='Item', gain='Gain',
        members='Members', rotation='Rotation', skills='Skill priority', basis='Measured against', tip='Tip', reason='Reason', advice='Advice', then=' → ', steps='; ', end='. ',
        cn='mainland China server', global_='global server', preview='creator preview server',
        vword='Version {v}', dates=('{a}', '{a} to {b}'),
        applies='{versions}{servers}; {n} guide{s} by {creators} ({platforms}, published {dates}; read {read})',
        src_title='{title} ({platform}, {creator}, {date})',
        title='{name} guide', tier_title='Tier list', beginner_title='Beginner guide',
        role='Role and rating', pulls='Pulls', build='Level, skills and copies', gear='Motives and gear', teams='Teams and rotations', play='How to play',
        w_role='rating', w_pulls='pulls', w_build='level and skills', w_gear='Motives and gear', w_teams='teams', w_play='play',
        desc='Player advice on {name} from {n} {platforms} guide{s}: {topics}.',
        tdesc='Silver Palace tier lists by {k} {platforms} creator{ks}: {m} characters, each list in its own scale.',
        bdesc='Silver Palace beginner advice from {n} {platforms} guide{s}: {topics}.',
        idx_desc='Silver Palace player guides from {v} {platforms} video{vs}: {parts}.',
        idx_tier='tier lists', idx_beginner='beginner advice', idx_chars='{n} character guide{s}',
        caveat='Every rating and figure is the named creator\'s, for the version and server the creator played; a tier counts only on that creator\'s own scale.',
        tcaveat='A tier means something only within its own list: each creator uses a scale and criteria of their own.',
        idx_caveat='Every recommendation is a named creator\'s, for the version and server that creator played, not game data.',
        prelaunch=' The global launch was {launch}; published before it: {items}.', pre_item='{creator}, {date} ({server})', pre_item_bare='{creator}, {date}',
        same='Same end of the scale on two lists or more', top='top tier', bottom='bottom tier',
        agree='{who}{colon}the {end} on {n} lists ({where})', rest='{who} puts it at {v}',
        lists='Each list\'s tiers and conditions', home='Players\' tier lists, beginner advice and {n} character guide{s}, from {v} {platforms} video{vs}'),
    'zh-tw': dict(
        lead='，',
        by_char='各角色的梯度', notes='各榜的說明',
        section='社群攻略', guides='攻略', videos='攻略影片', sep='、', or_='或', paren='{a}（{b}）', colon='：',
        creator='創作者', video='攻略', published='發布日期', server='伺服器', version='遊戲版本', pages='頁面', character='角色',
        element='屬性', tier='梯度', scale='梯度（高到低）', conditions='條件', note='備註', item='項目', gain='收益',
        members='成員', rotation='出招順序', skills='技能加點順序', basis='比較基準', tip='技巧', reason='理由', advice='建議', then=' → ', steps='；', end='。',
        cn='國服', global_='國際服', preview='創作者體驗服',
        vword='{v} 版本', dates=('{a}', '{a} 至 {b}'),
        applies='{versions}{servers}；{creators}的 {n} 份攻略（{platforms}，{dates} 發布，{read} 讀取）',
        src_title='{title}（{platform}，{creator}，{date}）',
        title='{name}攻略', tier_title='強度榜', beginner_title='新手攻略',
        role='定位與評價', pulls='抽取', build='等級、技能與本性', gear='動機與裝備', teams='配隊與出招順序', play='操作',
        w_role='評價', w_pulls='抽取', w_build='養成', w_gear='動機與裝備', w_teams='配隊', w_play='操作',
        desc='{n} 份 {platforms} 玩家攻略對{name}的建議：{topics}。',
        tdesc='《白銀之城》的 {k} 份 {platforms} 玩家強度榜：{m} 名角色，各榜自有梯度。',
        bdesc='《白銀之城》新手建議，出自 {n} 份 {platforms} 攻略：{topics}。',
        idx_desc='《白銀之城》玩家攻略，出自 {v} 部 {platforms} 影片：{parts}。',
        idx_tier='強度榜', idx_beginner='新手建議', idx_chars='{n} 名角色的攻略',
        caveat='每項評價與數字都是具名創作者對其所玩版本與伺服器的看法；梯度只在該創作者自己的分級裡有意義。',
        tcaveat='梯度只在各自的榜內有意義：每位創作者的分級與評估條件各不相同。',
        idx_caveat='每項建議都是具名創作者對其所玩版本與伺服器的推薦，不是遊戲資料。',
        prelaunch='全球公測為 {launch}；在此之前發布的攻略：{items}。', pre_item='{creator} {date}（{server}）', pre_item_bare='{creator} {date}',
        same='兩份以上的榜排在同一端', top='最高一級', bottom='最低一級',
        agree='{who}{colon}{n} 份榜排在{end}（{where}）', rest='{who}排在 {v}',
        lists='各榜的梯度與條件', home='玩家的強度榜、新手建議與 {n} 名角色的攻略，出自 {v} 部 {platforms} 影片'),
    'zh-cn': dict(
        lead='，',
        by_char='各角色的梯度', notes='各榜的说明',
        section='社群攻略', guides='攻略', videos='攻略视频', sep='、', or_='或', paren='{a}（{b}）', colon='：',
        creator='创作者', video='攻略', published='发布日期', server='服务器', version='游戏版本', pages='页面', character='角色',
        element='属性', tier='梯度', scale='梯度（高到低）', conditions='条件', note='备注', item='项目', gain='收益',
        members='成员', rotation='出招顺序', skills='技能加点顺序', basis='比较基准', tip='技巧', reason='理由', advice='建议', then=' → ', steps='；', end='。',
        cn='国服', global_='国际服', preview='创作者体验服',
        vword='{v} 版本', dates=('{a}', '{a} 至 {b}'),
        applies='{versions}{servers}；{creators}的 {n} 份攻略（{platforms}，{dates} 发布，{read} 读取）',
        src_title='{title}（{platform}，{creator}，{date}）',
        title='{name}攻略', tier_title='强度榜', beginner_title='新手攻略',
        role='定位与评价', pulls='抽取', build='等级、技能与本性', gear='动机与装备', teams='配队与出招顺序', play='操作',
        w_role='评价', w_pulls='抽取', w_build='养成', w_gear='动机与装备', w_teams='配队', w_play='操作',
        desc='{n} 份 {platforms} 玩家攻略对{name}的建议：{topics}。',
        tdesc='《白银之城》的 {k} 份 {platforms} 玩家强度榜：{m} 名角色，各榜自有梯度。',
        bdesc='《白银之城》新手建议，出自 {n} 份 {platforms} 攻略：{topics}。',
        idx_desc='《白银之城》玩家攻略，出自 {v} 部 {platforms} 视频：{parts}。',
        idx_tier='强度榜', idx_beginner='新手建议', idx_chars='{n} 名角色的攻略',
        caveat='每项评价与数字都是具名创作者对其所玩版本与服务器的看法；梯度只在该创作者自己的分级里有意义。',
        tcaveat='梯度只在各自的榜内有意义：每位创作者的分级与评估条件各不相同。',
        idx_caveat='每项建议都是具名创作者对其所玩版本与服务器的推荐，不是游戏数据。',
        prelaunch='全球公测为 {launch}；在此之前发布的攻略：{items}。', pre_item='{creator} {date}（{server}）', pre_item_bare='{creator} {date}',
        same='两份以上的榜排在同一端', top='最高一级', bottom='最低一级',
        agree='{who}{colon}{n} 份榜排在{end}（{where}）', rest='{who}排在 {v}',
        lists='各榜的梯度与条件', home='玩家的强度榜、新手建议与 {n} 名角色的攻略，出自 {v} 部 {platforms} 视频'),
    'ja': dict(
        lead='、',
        by_char='キャラクター別のランク', notes='各リストの補足',
        section='コミュニティ攻略', guides='攻略', videos='攻略動画', sep='、', or_='または', paren='{a}（{b}）', colon='：',
        creator='投稿者', video='攻略', published='投稿日', server='サーバー', version='ゲームバージョン', pages='ページ', character='キャラクター',
        element='属性', tier='ランク', scale='ランク（上から順）', conditions='条件', note='注記', item='項目', gain='効果',
        members='メンバー', rotation='スキル回し', skills='スキル強化の優先順', basis='比較の基準', tip='コツ', reason='理由', advice='推奨', then=' → ', steps='；', end='。',
        cn='中国本土サーバー', global_='グローバル版', preview='クリエイター体験サーバー',
        vword='バージョン{v}', dates=('{a}', '{a}〜{b}'),
        applies='{versions}{servers}；{creators}の攻略 {n} 件（{platforms}、{dates} 投稿、{read} 確認）',
        src_title='{title}（{platform}、{creator}、{date}）',
        title='{name}攻略', tier_title='Tierリスト', beginner_title='初心者攻略',
        role='役割と評価', pulls='ガチャ', build='レベル・スキル・本性', gear='モーティヴと装備', teams='編成とスキル回し', play='操作',
        w_role='評価', w_pulls='ガチャ', w_build='育成', w_gear='モーティヴと装備', w_teams='編成', w_play='操作',
        desc='{platforms}のプレイヤー攻略 {n} 件による{name}への助言：{topics}。',
        tdesc='『白銀の城』の{platforms}投稿者 {k} 人によるTierリスト：キャラクター {m} 人、各リスト独自の段階。',
        bdesc='『白銀の城』の初心者向け助言（{platforms}の攻略 {n} 件）：{topics}。',
        idx_desc='『白銀の城』のプレイヤー攻略（{platforms}の動画 {v} 本）：{parts}。',
        idx_tier='Tierリスト', idx_beginner='初心者向け助言', idx_chars='キャラクター {n} 人の攻略',
        caveat='どの評価と数値も、名前のある投稿者がプレイしたバージョンとサーバーについてのものである。ランクはその投稿者自身の段階の中でのみ意味を持つ。',
        tcaveat='ランクはそれぞれのリストの中でのみ意味を持つ：投稿者ごとに段階と評価基準が異なる。',
        idx_caveat='どの推奨も、名前のある投稿者がプレイしたバージョンとサーバーでの推奨であり、ゲームデータではない。',
        prelaunch='全世界リリースは {launch}。それより前に投稿された攻略：{items}。', pre_item='{creator} {date}（{server}）', pre_item_bare='{creator} {date}',
        same='2つ以上のリストで同じ端に置かれたキャラクター', top='最上位', bottom='最下位',
        agree='{who}{colon}{n} つのリストで{end}（{where}）', rest='{who}は {v}',
        lists='各リストのランクと条件', home='プレイヤーのTierリスト、初心者向け助言、キャラクター {n} 人の攻略（{platforms}の動画 {v} 本）'),
    'ko': dict(
        lead=', ',
        by_char='캐릭터별 티어', notes='리스트별 설명',
        section='커뮤니티 공략', guides='공략', videos='공략 영상', sep=', ', or_=' 또는 ', paren='{a}({b})', colon=': ',
        creator='제작자', video='공략', published='게시일', server='서버', version='게임 버전', pages='페이지', character='캐릭터',
        element='속성', tier='티어', scale='티어(높은 순)', conditions='조건', note='비고', item='항목', gain='효과',
        members='멤버', rotation='스킬 순서', skills='스킬 레벨 우선순위', basis='비교 기준', tip='팁', reason='이유', advice='추천', then=' → ', steps='; ', end='. ',
        cn='중국 본토 서버', global_='글로벌 서버', preview='크리에이터 체험 서버',
        vword='{v} 버전', dates=('{a}', '{a}~{b}'),
        applies='{versions}{servers}; {creators}의 공략 {n}건({platforms}, {dates} 게시, {read} 확인)',
        src_title='{title} ({platform}, {creator}, {date})',
        title='{name} 공략', tier_title='티어 리스트', beginner_title='초보자 공략',
        role='역할과 평가', pulls='뽑기', build='레벨, 스킬, 本性', gear='동기와 장비', teams='파티와 스킬 순서', play='조작',
        w_role='평가', w_pulls='뽑기', w_build='육성', w_gear='동기와 장비', w_teams='파티', w_play='조작',
        desc='{platforms} 플레이어 공략 {n}건의 {name} 조언: {topics}.',
        tdesc='〈실버 팰리스〉 {platforms} 제작자 {k}명의 티어 리스트: 캐릭터 {m}명, 리스트마다 자체 등급.',
        bdesc='〈실버 팰리스〉 초보자 조언({platforms} 공략 {n}건): {topics}.',
        idx_desc='〈실버 팰리스〉 플레이어 공략({platforms} 영상 {v}편): {parts}.',
        idx_tier='티어 리스트', idx_beginner='초보자 조언', idx_chars='캐릭터 {n}명의 공략',
        caveat='모든 평가와 수치는 이름이 밝혀진 제작자가 자신이 플레이한 버전과 서버를 기준으로 낸 것이다. 티어는 그 제작자 자신의 등급 안에서만 의미가 있다.',
        tcaveat='티어는 각 리스트 안에서만 의미가 있다: 제작자마다 등급과 평가 기준이 다르다.',
        idx_caveat='모든 추천은 이름이 밝혀진 제작자가 자신이 플레이한 버전과 서버에서 한 추천이며 게임 데이터가 아니다.',
        prelaunch=' 글로벌 출시는 {launch}이며, 그 전에 게시된 공략은 {items}이다.', pre_item='{creator} {date}({server})', pre_item_bare='{creator} {date}',
        same='두 리스트 이상에서 같은 끝에 놓인 캐릭터', top='최상위', bottom='최하위',
        agree='{who}{colon}리스트 {n}개에서 {end}({where})', rest='{who}: {v}',
        lists='각 리스트의 티어와 조건', home='플레이어의 티어 리스트, 초보자 조언, 캐릭터 {n}명의 공략({platforms} 영상 {v}편)'),
}
# Other names of the section's pages, the same set in every language (with every language's title).
INDEX_ALIASES = ['Silver Palace guides', '白銀之城攻略', '白银之城攻略', '白銀の城 攻略', '실버 팰리스 공략']
TOPIC_ALIASES = {
    'tier-list': ['Silver Palace tier list', '白銀之城強度榜', '白银之城强度榜', '節奏榜', '节奏榜', '一图流'],
    'beginner': ['Silver Palace beginner guide', '白銀之城新手攻略', '白银之城新手攻略', '開荒攻略', '开荒攻略', '入坑攻略'],
}
HOME_LABEL = {'en': 'Community guides', 'zh-tw': '社群攻略', 'zh-cn': '社群攻略', 'ja': 'コミュニティ攻略', 'ko': '커뮤니티 공략'}


class Bad(Exception):
    """A record that does not resolve; the message says which and why."""


def die(msg):
    raise SystemExit(f'build_community: {msg}')


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)


def table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '| ' + ' | '.join('---' for _ in head) + ' |']
    out += ['| ' + ' | '.join(str(x).replace('|', '／').replace('\n', ' ') for x in r) + ' |' for r in rows]
    return '\n'.join(out) + '\n'


def bare(name):
    return name.strip('『』“”"\'')


# ---------------------------------------------------------------- OpenCC

_CC = {}


def cc(config):
    """OpenCC s2tw / tw2s; without the module, run this script again under uv with it."""
    if config not in _CC:
        try:
            from opencc import OpenCC
        except ImportError:
            if os.environ.get('BUILD_COMMUNITY_UV'):
                die('no opencc module even under uv')
            uv = shutil.which('uv')
            if not uv:
                die('needs the opencc module: uv run --with opencc-python-reimplemented python3 pipeline/build_community.py')
            env = {**os.environ, 'BUILD_COMMUNITY_UV': '1'}
            r = subprocess.run([uv, 'run', '--quiet', '--no-project', '--with', 'opencc-python-reimplemented',
                                'python3', '-I', str(Path(__file__).resolve()), *sys.argv[1:]], env=env)
            sys.exit(r.returncode)
        _CC[config] = OpenCC(config)
    return _CC[config]


def to_zh_cn(s):
    """zh-tw sentence -> zh-cn: mainland wording, then tw2s, placeholders kept."""
    out = []
    for p in re.split(r'(\{[^{}]*\})', s):
        if PH.fullmatch(p):
            out.append(p)
        else:
            for a, b in VOC:
                p = p.replace(a, b)
            out.append(cc('tw2s').convert(p))
    return ''.join(out)


# ---------------------------------------------------------------- names

class Names:
    """The names a placeholder resolves to, in every page language."""

    def __init__(self):
        self.chars = load(RECORDS / 'characters.json')
        self.by_slug = {c['slug']: c for c in self.chars}
        self.order = [c['slug'] for c in self.chars]
        self.elements = load(RECORDS / 'terms.json')['element']
        self.hand = load(NAMES)
        # The client's names in each language (records/gametext.json, pipeline/build_gametext.py), by id.
        gt = load(GAMETEXT) if GAMETEXT.exists() else {}
        self.gametext = {group: {x['id']: x['name'] for x in gt.get(key, [])} for group, key in (('motives', 'motives'), ('suits', 'suits'), ('catalysts', 'catalysts'))}
        if (LAB / 'release-roster.json').exists() and all((LAB / f).exists() for f in ('release-motives.json', 'release-suits.json', 'release-catalysts.json')):
            self.terms = self._from_lab()
            self.from_lab = True
        elif TERMS.exists():
            self.terms = load(TERMS)
            self.from_lab = False
        else:
            die('cache/lab/ and records/community-terms.json are both missing: run python3 -I pipeline/fetch_official.py')
        self.forms = {k: v for k, v in self.hand['detective_forms'].items() if not k.startswith('_')}
        self.actions = {k: v for k, v in self.hand['actions'].items() if not k.startswith('_')}
        self.words = {k: v for k, v in self.hand['words'].items() if not k.startswith('_')}

    def _from_lab(self):
        def table_of(file, items_key=None):
            data = load(LAB / file)
            rows = data[items_key] if items_key else data
            out = {}
            for r in rows:
                out.setdefault(r['name'], {'id': r['id'], 'zh-TW': cc('s2tw').convert(r['name'])})
            return out
        pins = load(RECORDS / 'pins.json')['lab']
        return {
            '_about': 'Written by pipeline/build_community.py from the pinned game data (records/pins.json) in cache/lab/: the Simplified names a community claim may use, each with its id and its OpenCC s2tw conversion, so that a clone without cache/ builds the same pages. Do not edit; official names are in records/community-names.json.',
            'commit': pins['commit'],
            'roster': {r['name']: {'id': r['id'], 'title': r['title']} for r in load(LAB / 'release-roster.json')},
            'motives': table_of('release-motives.json', 'items'),
            'suits': table_of('release-suits.json'),
            'catalysts': table_of('release-catalysts.json'),
        }

    def save(self):
        if self.from_lab:
            TERMS.write_text(json.dumps(self.terms, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    def char(self, name):
        """A roster name -> (slug, form index or None)."""
        r = self.terms['roster'].get(name)
        if not r:
            raise Bad(f'{{chr:{name}}}: not a name of the released roster (release-roster.json `name`: {"、".join(self.terms["roster"])})')
        rec = next((c for c in self.chars if c['id'] == r['id']), None)
        if rec:
            return rec['slug'], (0 if len(rec['forms']) > 1 else None)
        if r['id'] in self.forms:
            return 'detective', self.forms[r['id']]
        raise Bad(f'{{chr:{name}}} (lab id {r["id"]}) has no record in records/characters.json; an announced character gets no claim')

    def char_name(self, slug, lang, form=None):
        rec = self.by_slug[slug]
        name = bare(rec['name'][REC_LANG[lang]])
        if form is not None and len(rec['forms']) > 1:
            return T[lang]['paren'].format(a=name, b=rec['forms'][form]['epithet'][REC_LANG[lang]])
        return name

    def thing(self, kind, name, lang):
        """A Motive, suit or catalyst by its Simplified data name."""
        group = {'motive': 'motives', 'suit': 'suits', 'catalyst': 'catalysts'}[kind]
        r = self.terms[group].get(name)
        if not r:
            raise Bad(f'{{{kind}:{name}}}: not a name in release-{group}.json')
        if lang == 'zh-cn':
            return name
        game = self.gametext.get(group, {}).get(r['id'])
        if game:
            return game[REC_LANG[lang]]
        official = self.hand.get(group, {}).get(r['id'], {})
        if REC_LANG[lang] in official:
            return official[REC_LANG[lang]]
        return r['zh-TW'] if lang == 'zh-tw' else name

    def one(self, kind, arg, lang, link=False):
        if kind == 'chr':
            slug, form = self.char(arg)
            n = self.char_name(slug, lang, form)
            return f'[{n}](/{PREFIX[lang]}characters/{slug}/)' if link else n
        if kind == 'el':
            if arg not in self.elements:
                raise Bad(f'{{el:{arg}}}: not an element of records/terms.json ({" ".join(self.elements)})')
            return self.elements[arg][REC_LANG[lang]]
        if kind == 'dupe':
            if not re.fullmatch(r'[0-6]', arg):
                raise Bad(f'{{dupe:{arg}}}: n is 0 to 6')
            return self.hand['dupe'][REC_LANG[lang]].format(n=arg)
        if kind == 'term':
            if arg not in self.words:
                raise Bad(f'{{term:{arg}}}: not a word of records/community-names.json `words` ({" ".join(self.words)})')
            return self.words[arg][REC_LANG[lang]]
        return self.thing(kind, arg, lang)

    def word(self, key, lang):
        """A word of a table (`words`, key: the Simplified word)."""
        return self.words[key][REC_LANG[lang]]

    def skill(self, what, lang):
        """A skill-priority entry: a word of `words`, else of `actions`."""
        got = self.words.get(what) or self.actions.get(what)
        if not got:
            raise Bad(f'skills: {what!r} is no word of records/community-names.json `words` or `actions`')
        return got[REC_LANG[lang]]

    def form(self, name):
        """A tier claim's `form` (a roster name of the Detective) -> the form index."""
        slug, form = self.char(name)
        if form is None:
            raise Bad(f'form {name!r}: not a form of a character with two forms')
        return slug, form

    def thing_s(self, name, lang):
        """A name no data file has, or a creator's figure or text as written: Simplified, and its s2tw
        conversion on zh-tw pages, as for a name with no official string (owner, 2026-12-14)."""
        return cc('s2tw').convert(name) if lang == 'zh-tw' else name

    def acts(self, do, lang):
        """'普攻*3 > 战技 > 奇袭技' -> the actions in order, in the page's language."""
        out = []
        for w in do.split('>'):
            w = w.strip()
            m = re.fullmatch(r'(.+?)\s*[*×x](\d+)', w)
            w, n = (m.group(1), m.group(2)) if m else (w, '')
            if w not in self.actions:
                raise Bad(f'unknown action {w!r} in {do!r} (one of {" ".join(self.actions)}; add a word to records/community-names.json `actions` with its notice)')
            out.append(self.actions[w][REC_LANG[lang]] + (f' ×{n}' if n else ''))
        return T[lang]['then'].join(out)


def make_fill(names):
    def fill(text, lang, link=False):
        """Placeholders in a sentence -> names in the page's language (chr linked to its fact page with link=True)."""
        def one(m):
            return names.one(m.group(1), m.group(2), lang, link)

        if lang == 'ko':
            def josa(m):
                name, shown, p = names.one(m.group(1), m.group(2), lang), one(m), m.group(3)
                last = name.rstrip(')）]」』\'" ')[-1:]
                if '가' <= last <= '힣':
                    jong = (ord(last) - 0xAC00) % 28
                elif last in KO_DIGIT_JONG:
                    jong = KO_DIGIT_JONG[last]
                else:
                    return shown + p  # a name in another script keeps the particle as written
                if p in ('로', '으로', '(으)로'):
                    return shown + ('로' if jong in (0, 8) else '으로')  # 8: ㄹ
                pair = KO_JOSA[p[0]]
                return shown + (pair[0] if jong else pair[1])
            text = re.sub(PH.pattern + JOSA, josa, text)
        out = PH.sub(one, text)
        if re.search(r'[{}]', out):
            raise Bad(f'a brace left in {text!r} (a placeholder is {{chr|motive|suit|catalyst|el|dupe|term:…}})')
        return out
    return fill


# ---------------------------------------------------------------- validation

SOURCE_FIELDS = ('id', 'creator', 'platform', 'title', 'url', 'published', 'read', 'server', 'version')
DATE = re.compile(r'\d{4}-\d{2}-\d{2}')


def lang_obj(c, key, errs, where, converted=False):
    v = c.get(key)
    if not isinstance(v, dict):
        errs.append(f'{where}: {key} is an object with {", ".join(TEXT_LANGS)}')
        return False
    extra, missing = set(v) - set(TEXT_LANGS) - {'zh-cn'}, [x for x in TEXT_LANGS if not (isinstance(v.get(x), str) and v[x].strip())]
    if 'zh-cn' in v and not converted:
        errs.append(f'{where}: {key} has zh-cn; zh-cn is converted from zh-tw by the build')
    elif extra:
        errs.append(f'{where}: {key} has unknown languages {sorted(extra)}')
    if missing:
        errs.append(f'{where}: {key} lacks {", ".join(missing)}')
    return not missing


def check_sources(sources, errs):
    for s in sources.values():
        where = f'source {s.get("id")!r}'
        for f in SOURCE_FIELDS:
            if not s.get(f):
                errs.append(f'{where}: missing {f}')
        if s.get('id') and not re.fullmatch(r'[a-z0-9][a-z0-9-]*', s['id']):
            errs.append(f'{where}: id is <creator-slug>-<topic>, lowercase ascii')
        if s.get('platform') and s['platform'] not in PLATFORMS:
            errs.append(f'{where}: platform is one of {PLATFORMS}')
        if s.get('url') and not re.fullmatch(r'https://www\.bilibili\.com/video/BV[0-9A-Za-z]{10}/', s['url']):
            errs.append(f'{where}: url is https://www.bilibili.com/video/<BV>/')
        for f in ('published', 'read'):
            if s.get(f) and not DATE.fullmatch(s[f]):
                errs.append(f'{where}: {f} is YYYY-MM-DD')
        if s.get('server') and s['server'] not in SERVERS:
            errs.append(f'{where}: server is one of {", ".join(SERVERS)}')
        if s.get('version') and not re.fullmatch(r'\d+\.\d+', str(s['version'])):
            errs.append(f'{where}: version is like "1.0"')
        if 'scale' in s and not (isinstance(s['scale'], list) and s['scale'] and all(isinstance(x, str) and x for x in s['scale'])):
            errs.append(f'{where}: scale is the list of tiers, best first')
        if 'conditions' in s and not isinstance(s['conditions'], str):
            errs.append(f'{where}: conditions is the creator\'s text, Simplified as written')


def ph_list(c, key, kinds, errs, where):
    v = c.get(key)
    if not isinstance(v, list) or not v:
        errs.append(f'{where}: {key} is a list of placeholders')
        return []
    for x in v:
        m = PH.fullmatch(x) if isinstance(x, str) else None
        if not m or m.group(1) not in kinds:
            errs.append(f'{where}: {key} holds {x!r}, not one {"/".join(kinds)} placeholder')
    return v


def validate(claims, sources, names, fill, errs, converted=False):
    """Every check a claim must pass; every sentence resolved in every language (zh-cn included where converted)."""
    teams = {(c.get('source'), c.get('key')) for c in claims if c.get('kind') == 'team'}
    for i, c in enumerate(claims):
        where = f'claim {i + 1} ({c.get("source")}, {c.get("kind")}, {c.get("subject")})'
        s = sources.get(c.get('source'))
        if not s:
            errs.append(f'{where}: unknown source {c.get("source")!r}')
            continue
        kind = c.get('kind')
        if kind not in KINDS:
            errs.append(f'{where}: kind is one of {", ".join(KINDS)}')
            continue
        extra = sorted(set(c) - COMMON - FIELDS[kind])
        if extra:
            errs.append(f'{where}: a {kind} claim has no field {", ".join(extra)} (fields: {", ".join(sorted(FIELDS[kind]))})')
        if ('at' in c) == ('reply' in c):
            errs.append(f'{where}: a claim rests on one of at (second of the video) or reply (rpid of the creator\'s comment)')
        if 'at' in c and not (isinstance(c['at'], int) and c['at'] >= 0):
            errs.append(f'{where}: at is a whole number of seconds')
        if 'part' in c and not (isinstance(c['part'], int) and c['part'] >= 2 and 'at' in c):
            errs.append(f'{where}: part is the part (分P) of the video, 2 or more, that `at` counts within')
        if 'reply' in c and not re.fullmatch(r'\d+', str(c['reply'])):
            errs.append(f'{where}: reply is the rpid of the creator\'s comment')
        subj = c.get('subject')
        if subj not in names.by_slug and subj not in TOPIC_PAGES:
            errs.append(f'{where}: subject is a slug of records/characters.json or one of {", ".join(TOPIC_PAGES)}')
        if kind in ('tier', 'build') and subj not in names.by_slug:
            errs.append(f'{where}: a {kind} claim\'s subject is a character slug')
        if kind == 'tier':
            if c.get('value') not in s.get('scale', []):
                errs.append(f'{where}: value {c.get("value")!r} is not in the scale of {s["id"]} ({s.get("scale")})')
            if 'cond' in c and not (isinstance(c['cond'], str) and PH.fullmatch(c['cond'])):
                errs.append(f'{where}: a tier\'s cond is one placeholder, e.g. "{{dupe:6}}"')
            if 'group' in c and not (isinstance(c['group'], str) and c['group'].strip()):
                errs.append(f'{where}: group is the creator\'s column or row name, Simplified as written')
            if 'form' in c:
                try:
                    slug, _ = names.form(str(c['form']))
                    if slug != subj:
                        errs.append(f'{where}: form {c["form"]!r} is a form of {slug}, not of {subj}')
                except Bad as e:
                    errs.append(f'{where}: {e}')
        if kind in ('tip', 'reason') and c.get('topic') not in TOPICS:
            errs.append(f'{where}: topic is one of {", ".join(TOPICS)}')
        if kind in ('tip', 'reason', 'pull'):
            lang_obj(c, 'text', errs, where, converted)
        if kind == 'gain':
            item = c.get('item', '')
            m = PH.fullmatch(item) if isinstance(item, str) else None
            if not m or m.group(1) not in ('dupe', 'motive'):
                errs.append(f'{where}: item is one {{dupe:n}} or {{motive:X}}')
            if not (isinstance(c.get('value'), str) and c['value'].strip()):
                lang_obj(c, 'value', errs, where, converted)  # else the creator's figure as written
            if 'basis' in c:
                lang_obj(c, 'basis', errs, where, converted)
        if kind == 'team':
            if not c.get('key'):
                errs.append(f'{where}: a team needs key (the creator\'s name for it, Simplified)')
            lang_obj(c, 'label', errs, where, converted)
            if not (isinstance(c.get('members'), list) and c['members'] and all(isinstance(sl, list) and sl for sl in c['members'])):
                errs.append(f'{where}: members is a list of slots, each a list of {{chr:X}}, the creator\'s pick first')
            else:
                for n, sl in enumerate(c['members']):
                    ph_list({'slot': sl}, 'slot', ('chr',), errs, f'{where} slot {n + 1}')
        if kind == 'rotation':
            if 'team' in c and (c['source'], c['team']) not in teams:
                errs.append(f'{where}: team {c.get("team")!r} names no team of {c["source"]} (leave it out, and name a variant in `variant`)')
            if 'variant' in c:
                lang_obj(c, 'variant', errs, where, converted)
            steps = c.get('steps')
            if not (isinstance(steps, list) and steps):
                errs.append(f'{where}: steps is a list of {{who, do, note}}')
                steps = []
            for n, st in enumerate(steps):
                if not isinstance(st, dict):
                    errs.append(f'{where} step {n + 1}: a step is an object')
                    continue
                if set(st) - {'who', 'do', 'note'}:
                    errs.append(f'{where} step {n + 1}: a step has only who, do and note')
                if st.get('who') is not None and not (PH.fullmatch(str(st['who'])) and st['who'].startswith('{chr:')):
                    errs.append(f'{where} step {n + 1}: who is one {{chr:X}} or null')
                if not st.get('do') and 'note' not in st:
                    errs.append(f'{where} step {n + 1}: a step needs do or note')
                if 'note' in st:
                    lang_obj(st, 'note', errs, f'{where} step {n + 1}', converted)
        if kind == 'build':
            if not any(k in c for k in ('motive', 'suit', 'catalyst', 'stats', 'revelation', 'skills', 'dupes')):
                errs.append(f'{where}: a build needs one of motive, suit, catalyst, stats, revelation, skills, dupes')
            for k in ('motive', 'suit', 'catalyst'):
                if k in c:
                    ph_list(c, k, (k,), errs, where)
            if 'stats' in c:
                st = c['stats']
                if not isinstance(st, dict) or not set(st) <= {'main', 'sub'} or not st:
                    errs.append(f'{where}: stats is {{main, sub}}, each the creator\'s text or an object with {", ".join(TEXT_LANGS)}')
                else:
                    for k, v in st.items():
                        if isinstance(v, dict):
                            lang_obj(st, k, errs, f'{where} stats', converted)
                        elif not (isinstance(v, str) and v.strip()):
                            errs.append(f'{where}: stats.{k} is text')
            if 'revelation' in c and not (isinstance(c['revelation'], list) and c['revelation'] and all(isinstance(x, str) and x.strip() and '{' not in x for x in c['revelation'])):
                errs.append(f'{where}: revelation is a list of the 启示 names as shown, Simplified')
            if 'skills' in c:
                sk = c['skills']
                if not (isinstance(sk, list) and sk and all(isinstance(x, dict) and set(x) <= {'what', 'share'} and isinstance(x.get('what'), str) for x in sk)):
                    errs.append(f'{where}: skills is a list of {{"what": a word, "share": the creator\'s figure}}, highest priority first')
                else:
                    for x in sk:
                        if 'share' in x and not (isinstance(x['share'], str) and x['share'].strip()):
                            errs.append(f'{where}: skills share is the creator\'s figure as written')
                        try:
                            names.skill(x['what'], 'en')
                        except Bad as e:
                            errs.append(f'{where}: {e}')
            if 'dupes' in c and not (isinstance(c['dupes'], list) and c['dupes'] and all(isinstance(n, int) and 0 <= n <= 6 for n in c['dupes'])
                                     and len(set(c['dupes'])) == len(c['dupes'])):
                errs.append(f'{where}: dupes is a list of the 本性 levels recommended, 0 to 6')
        for key in ('cond', 'note'):
            if key in c and not (kind == 'tier' and key == 'cond'):
                lang_obj(c, key, errs, where, converted)
        # Every placeholder and sentence resolves in every language.
        for lang in LANGS:
            try:
                for key in TEXT_KEYS:
                    if isinstance(c.get(key), dict) and c[key].get(lang):
                        fill(c[key][lang], lang)
                for x in [c.get('item'), c.get('cond') if kind == 'tier' else None] \
                        + [m for sl in (c.get('members') or []) if isinstance(sl, list) for m in sl] \
                        + [m for k in ('motive', 'suit', 'catalyst') for m in (c.get(k) or [])]:
                    if isinstance(x, str):
                        fill(x, lang)
                for st in c.get('steps') or []:
                    if not isinstance(st, dict):
                        continue
                    if st.get('who'):
                        fill(st['who'], lang)
                    if st.get('do'):
                        names.acts(st['do'], lang)
                    if isinstance(st.get('note'), dict) and st['note'].get(lang):
                        fill(st['note'][lang], lang)
                if isinstance(c.get('stats'), dict):
                    for v in c['stats'].values():
                        if isinstance(v, dict) and v.get(lang):
                            fill(v[lang], lang)
            except Bad as e:
                errs.append(f'{where} [{lang}]: {e}')
                break
    # A tier source has a scale.
    for s in sources.values():
        if any(c.get('kind') == 'tier' and c.get('source') == s['id'] for c in claims) and not s.get('scale'):
            errs.append(f'source {s["id"]}: has tier claims but no scale')


def add_zh_cn(claims):
    for c in claims:
        for key in TEXT_KEYS:
            if isinstance(c.get(key), dict) and c[key].get('zh-tw'):
                c[key]['zh-cn'] = to_zh_cn(c[key]['zh-tw'])
        for st in c.get('steps') or []:
            if isinstance(st, dict) and isinstance(st.get('note'), dict) and st['note'].get('zh-tw'):
                st['note']['zh-cn'] = to_zh_cn(st['note']['zh-tw'])
        if isinstance(c.get('stats'), dict):
            for v in c['stats'].values():
                if isinstance(v, dict) and v.get('zh-tw'):
                    v['zh-cn'] = to_zh_cn(v['zh-tw'])


def copy_claims(claims):
    return json.loads(json.dumps(claims))


# ---------------------------------------------------------------- --check

def read_drafts(target):
    """A file or a folder of JSON files: every `sources`/`source` and `claims` in them."""
    p = Path(target)
    files = sorted(p.glob('*.json')) if p.is_dir() else [p]
    if not files:
        die(f'no JSON file in {target}')
    sources, claim_sets = {}, []
    for f in files:
        d = load(f)
        if isinstance(d, list):
            d = {'claims': d}
        for s in d.get('sources', []) + ([d['source']] if isinstance(d.get('source'), dict) else []):
            sources[s.get('id')] = s
        if 'claims' in d:
            claim_sets.append((f, d['claims']))
    return sources, claim_sets


# The game words a sentence writes as {term:X} (community spec, draft 2); records/community-names.json `words` resolves them.
TERM_WORDS = ('动机', '启示', '行装', '谐振', '效应伤害', '催化剂', '反应釜', '普攻', '技能', '绝技', '奇袭技', '处决', '蓄力攻击')


def literal_terms(claims):
    """zh-tw sentences that write one of TERM_WORDS outside a placeholder (a note, not a failure: 技能 in 技能等級 is no Skill)."""
    out = []
    for i, c in enumerate(claims):
        objs = [c[k] for k in TEXT_KEYS if isinstance(c.get(k), dict)] + [st['note'] for st in c.get('steps') or [] if isinstance(st, dict) and isinstance(st.get('note'), dict)]
        for o in objs:
            bare_text = PH.sub('', o.get('zh-tw', ''))
            hits = [w for w in TERM_WORDS if cc('s2tw').convert(w) in bare_text]
            if hits:
                out.append(f'claim {i + 1} ({c.get("kind")}, {c.get("subject")}): {"、".join(hits)} in {o["zh-tw"][:40]!r}')
    return out


def check(target, sources_file):
    names = Names()
    fill = make_fill(names)
    sources = {}
    if (REC / 'sources.json').exists():
        sources.update({s['id']: s for s in load(REC / 'sources.json')['sources']})
    if sources_file:
        sources.update({s['id']: s for s in load(sources_file)['sources']})
    drafts, claim_sets = read_drafts(target)
    sources.update(drafts)
    if not claim_sets:
        die(f'no claims in {target}')
    errs, notes = [], []
    mine_src = set(drafts) | ({s['id'] for s in load(sources_file)['sources']} if sources_file else set())
    check_sources({k: v for k, v in sources.items() if k in mine_src}, errs)
    total = 0
    for f, claims in claim_sets:
        claims = copy_claims(claims)
        mine = []
        validate(claims, sources, names, fill, mine)
        if not mine:
            add_zh_cn(claims)
            validate(claims, sources, names, fill, mine, converted=True)  # the converted zh-cn sentences resolve too
        errs += [f'{f.name}: {e}' for e in mine]
        notes += [f'{f.name}: {n}' for n in literal_terms(claims)]
        total += len(claims)
    if notes:
        print('\n'.join(notes), file=sys.stderr)
        print(f'note: {len(notes)} sentence(s) write a word that has a {{term:X}} placeholder; use the placeholder where the word means that game word', file=sys.stderr)
    if errs:
        print('\n'.join(errs), file=sys.stderr)
        print(f'FAIL: {len(errs)} problem(s) in {len(claim_sets)} claims file(s)', file=sys.stderr)
        return 1
    print(f'claims valid: {total} in {len(claim_sets)} file(s); every sentence resolves in {", ".join(LANGS)}')
    return 0


# ---------------------------------------------------------------- what is shown

def part_of(c):
    k = c['kind']
    if k == 'tier':
        return 'tier'
    if k == 'pull':
        return 'pulls'
    if k == 'gain':
        return 'build' if c['item'].startswith('{dupe:') else 'gear'
    if k in ('team', 'rotation'):
        return 'teams'
    if k == 'build':
        return 'gear'
    return c['topic']


def row_of(c):
    """A tier claim's row on the tier list: (character slug, form index or None)."""
    return (c['subject'], c.get('_form'))


def page_of(c):
    return 'tier-list' if c['kind'] == 'tier' else c['subject']


def vkey(s):
    return tuple(int(x) for x in str(s['version']).split('.'))


def newer(s):
    return (s['published'], s['read'], s['id'])


def shown(claims, sources):
    """The claims a page shows: the newest version on each page; of one creator's guides on one page
    and part, the newest guide's claims."""
    top = {}
    for c in claims:
        p = page_of(c)
        top[p] = max(top.get(p, ()), vkey(sources[c['source']]))
    claims = [c for c in claims if vkey(sources[c['source']]) == top[page_of(c)]]
    best = {}
    for c in claims:
        s = sources[c['source']]
        key = (s.get('group') or s['creator'], page_of(c), part_of(c))
        if key not in best or newer(s) > newer(sources[best[key]]):
            best[key] = s['id']
    return [c for c in claims if best[(sources[c['source']].get('group') or sources[c['source']]['creator'], page_of(c), part_of(c))] == c['source']]


def at(c):
    return (1 if 'reply' in c else 0, c.get('part', 1), c.get('at', 0), int(c.get('reply', 0) or 0))


def once_per_section(body, urls):
    """Each h2 section links each source once, at its first mention (../COMMUNITY.md); later mentions keep the name."""
    link = re.compile(r'\[([^\]]+)\]\((https?://[^)\s]+)\)')
    out = []
    for part in re.split(r'(?m)^(?=## )', body):
        done = set()

        def one(m):
            u = m.group(2)
            if u not in urls:
                return m.group(0)
            if u in done:
                return m.group(1)
            done.add(u)
            return m.group(0)
        out.append(link.sub(one, part))
    return ''.join(out)


# ---------------------------------------------------------------- pages

def build(rec):
    names = Names()
    fill = make_fill(names)
    guides_file = ROOT / 'src' / 'community-guides.json'
    # Clear what an earlier run wrote, so a page whose guides left the records goes with them.
    for lang in LANGS:
        d = DOCS / PREFIX[lang] / 'community'
        if d.exists():
            for f in d.glob('*.md'):
                f.unlink()
            if not any(d.iterdir()):
                d.rmdir()
    src_path = rec / 'sources.json'
    sources = {s['id']: s for s in load(src_path)['sources']} if src_path.exists() else {}
    claims = load(rec / 'claims.json')['claims'] if (rec / 'claims.json').exists() else []
    if not claims:
        guides_file.write_text('[]\n')
        home_rows(None)
        names.save()
        print('community: no guide in the records; no page written')
        return
    claims = copy_claims(claims)
    errs = []
    check_sources(sources, errs)
    validate(claims, sources, names, fill, errs)
    if errs:
        die('\n  ' + '\n  '.join(errs))
    add_zh_cn(claims)
    validate(claims, sources, names, fill, errs, converted=True)
    if errs:
        die('\n  ' + '\n  '.join(errs))

    for c in claims:
        if c['kind'] == 'tier' and 'form' in c:
            c['_form'] = names.form(c['form'])[1]
    view = shown(claims, sources)
    tiers = [c for c in view if c['kind'] == 'tier']
    chars = [x for x in names.order if any(c['subject'] == x and c['kind'] != 'tier' for c in view)]
    pages = (['tier-list'] if tiers else []) + (['beginner'] if any(c['subject'] == 'beginner' for c in view) else []) + chars
    all_urls = {s['url'] for s in sources.values()}
    used = {}  # page -> sources shown on it

    for lang in LANGS:
        t, p = T[lang], PREFIX[lang]

        def who(s):
            return s['creator']

        def head(s):
            return f"[{who(s)}]({s['url']}) ({s['published']})"

        def plats(srcs):
            ps = sorted({s['platform'] for s in srcs})
            return ' and '.join(ps) if lang == 'en' and len(ps) == 2 else t['sep'].join(ps)

        def server(s):
            """The server the guide's frames show; `unknown` (none shown) is a dash, and left out of lists."""
            return '—' if s['server'] == 'unknown' else t['global_' if s['server'] == 'global' else s['server']]

        def creators(srcs):
            return t['sep'].join(dict.fromkeys(who(s) for s in srcs))

        def applies(srcs):
            vs = sorted({str(s['version']) for s in srcs}, key=lambda v: tuple(map(int, v.split('.'))))
            dates = sorted(s['published'] for s in srcs)
            one, two = t['dates']
            return t['applies'].format(
                versions=t['sep'].join(t['vword'].format(v=v) for v in vs),
                servers=''.join(t['lead'] + x for x in [t['sep'].join(dict.fromkeys(server(s) for s in sorted(srcs, key=lambda s: SERVERS.index(s['server'])) if s['server'] != 'unknown'))] if x),
                n=len(srcs), s='' if len(srcs) == 1 else 's', platforms=plats(srcs), creators=creators(srcs),
                dates=one.format(a=dates[0]) if dates[0] == dates[-1] else two.format(a=dates[0], b=dates[-1]),
                read=t['sep'].join(sorted({s['read'] for s in srcs})))

        def caveat(base, srcs):
            pre = [s for s in srcs if s['published'] < LAUNCH_DATE]
            if not pre:
                return base
            items = t['sep'].join(dict.fromkeys(  # one creator's two guides of one day and server read as one item
                t['pre_item' if s['server'] != 'unknown' else 'pre_item_bare'].format(creator=who(s), date=s['published'], server=server(s)) for s in pre))
            return base + t['prelaunch'].format(launch=LAUNCH[lang], items=items)

        def front(title, desc, appl, cav, srcs, aliases):
            if len(desc) > DESC_MAX[lang]:
                die(f'{lang} description is longer than {DESC_MAX[lang]}: {desc}')
            fm = ['---', f'title: {yaml_str(title)}', f'description: {yaml_str(desc)}', 'aliases:']
            fm += [f'  - {yaml_str(a)}' for a in aliases if a != title]
            fm += [f'appliesTo: {yaml_str(appl)}', f"lastVerified: {max(s['read'] for s in srcs)}", f'caveat: {yaml_str(cav)}', 'sources:']
            for s in srcs:
                fm += [f"  - title: {yaml_str(t['src_title'].format(title=s['title'], platform=s['platform'], creator=who(s), date=s['published']))}",
                       f"    url: {s['url']}"]
            return fm + ['---', '']

        def write(rel, fm, body):
            out = DOCS / p / 'community' / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text('\n'.join(fm + [once_per_section(body, all_urls).rstrip('\n'), '']), encoding='utf-8')

        def page_title(page, lg):
            if page == 'tier-list':
                return T[lg]['tier_title']
            if page == 'beginner':
                return T[lg]['beginner_title']
            return T[lg]['title'].format(name=names.char_name(page, lg))

        def aliases(page):
            out = [page_title(page, lg) for lg in LANGS]
            if page in TOPIC_ALIASES:
                out += TOPIC_ALIASES[page]
            return list(dict.fromkeys(out))

        def srcs_of(cs):
            return sorted({c['source']: sources[c['source']] for c in cs}.values(), key=lambda s: (s['published'], s['id']))

        # ---- the parts (h2) of a guide page: a character, the beginner page, or the tier list's notes
        def label(c):
            return {'reason': t['reason'], 'tip': t['tip'], 'pull': t['advice']}.get(c['kind'], t['tip'])

        def text(c):
            return fill(c['text'][lang], lang, link=True)

        def tier_cell(cs, group=True, form=False):
            """One list's tiers for one row: the plain tier first, then each one the creator ties to a condition
            (本性 6); the creator's group (主C, 辅助) as written; on a character page, the Detective's form."""
            s = sources[cs[0]['source']]
            cs = sorted(cs, key=lambda c: ('cond' in c, s['scale'].index(c['value'])))
            out = []
            for c in cs:
                bits = ([fill(c['cond'], lang)] if c.get('cond') else []) \
                    + ([names.by_slug[c['subject']]['forms'][c['_form']]['epithet'][REC_LANG[lang]]] if form and c.get('_form') is not None else [])
                out.append(t['paren'].format(a=c['value'], b=t['sep'].join(bits)) if bits else c['value'])
            groups = list(dict.fromkeys(c['group'] for c in cs if c.get('group')))
            cell = t['sep'].join(out)
            return f"「{'／'.join(groups)}」 {cell}" if group and groups else cell

        def parts(cs, corner):
            """cs: the claims of one page; corner: a one-item list, the first table's corner cell (then emptied)."""
            def cell():
                return corner.pop() if corner else ''
            body = []
            srcs = srcs_of(cs)
            subj = {c['subject'] for c in cs}
            subj = next(iter(subj)) if len(subj) == 1 and next(iter(subj)) in names.by_slug else None

            def who_of(st):
                """A step's character, left out on that character's own page."""
                if not st.get('who'):
                    return ''
                if subj and names.char(PH.fullmatch(st['who']).group(2))[0] == subj:
                    return ''
                return fill(st['who'], lang)

            def rotation(r):
                steps = []
                for st in r['steps']:
                    done = names.acts(st['do'], lang) if st.get('do') else ''
                    note = fill(st['note'][lang], lang).rstrip('.。') if st.get('note') else ''  # no stop inside the brackets
                    core = t['paren'].format(a=done, b=note) if done and note else done or note
                    w = who_of(st)
                    steps.append(f"{w}{t['colon']}{core}" if w else core)
                tail = (t['end'] + fill(r['note'][lang], lang)) if r.get('note') else ''
                return [fill(r['variant'][lang], lang) if r.get('variant') else t['rotation'], t['steps'].join(steps) + tail]

            for key in TOPICS:
                got = []
                if key == 'role':
                    trows = {}
                    for c in cs:
                        if c['kind'] == 'tier':
                            trows.setdefault(c['source'], []).append(c)
                    if trows:
                        got.append(table([cell(), t['tier'], t['scale']],
                                         [[head(sources[sid]), tier_cell(tc, form=True), ' > '.join(sources[sid]['scale'])] for sid, tc in trows.items()]))
                for s in srcs:
                    mine = sorted([c for c in cs if c['source'] == s['id'] and c['kind'] != 'tier' and part_of(c) == key], key=at)
                    # A build's skill priority and 本性 go under level and skills; its gear under Motives and gear.
                    builds = sorted([c for c in cs if c['source'] == s['id'] and c['kind'] == 'build'], key=at)
                    if not mine and not (key == 'build' and any(b.get('skills') or b.get('dupes') for b in builds)):
                        continue
                    if key == 'build':
                        for b in builds:
                            rows = []
                            if b.get('skills'):
                                rows.append([t['skills'], ' > '.join(
                                    t['paren'].format(a=names.skill(x['what'], lang), b=names.thing_s(x['share'], lang)) if x.get('share') else names.skill(x['what'], lang)
                                    for x in b['skills'])])
                            if b.get('dupes'):
                                rows.append([names.word('本性', lang), t['sep'].join(names.one('dupe', str(n), lang) for n in b['dupes'])])
                            if rows:
                                got.append(table([cell(), head(s)], rows))
                    if key == 'gear':
                        for b in [c for c in mine if c['kind'] == 'build']:
                            rows = []
                            for k, w in (('motive', '动机'), ('suit', '套装'), ('catalyst', '催化剂')):
                                if b.get(k):
                                    rows.append([names.word(w, lang), t['sep'].join(fill(x, lang) for x in b[k])])
                            if b.get('revelation'):
                                rows.append([names.word('启示', lang), t['sep'].join(names.thing_s(x, lang) for x in b['revelation'])])
                            for k, w in (('main', '主属性'), ('sub', '副属性')):
                                v = (b.get('stats') or {}).get(k)
                                if v:
                                    rows.append([names.word(w, lang), fill(v[lang], lang) if isinstance(v, dict) else names.thing_s(v, lang)])
                            if b.get('note'):
                                rows.append([t['note'], fill(b['note'][lang], lang)])
                            if rows:
                                got.append(table([cell(), head(s)], rows))
                    gains = [c for c in mine if c['kind'] == 'gain']
                    # One table per basis: the figures measured against one thing, that thing in the last row.
                    for basis in dict.fromkeys(json.dumps(c.get('basis'), sort_keys=True) for c in gains):
                        gs = [c for c in gains if json.dumps(c.get('basis'), sort_keys=True) == basis]
                        cond = any(c.get('cond') for c in gs)
                        rows = [[fill(c['item'], lang), fill(c['value'][lang], lang) if isinstance(c['value'], dict) else names.thing_s(c['value'], lang)]
                                + ([fill(c['cond'][lang], lang) if c.get('cond') else '—'] if cond else [])
                                for c in sorted(gs, key=at)]  # the creator's order (stable within one second)
                        if gs[0].get('basis'):
                            rows.append([t['basis'], fill(gs[0]['basis'][lang], lang)] + ([''] if cond else []))
                        got.append(table([t['item'], t['gain'] + t['colon'] + head(s)] + ([t['conditions']] if cond else []), rows))
                    tips = [c for c in mine if c['kind'] in ('tip', 'reason', 'pull')]
                    if tips:
                        got.append(table([cell(), head(s)], [[label(c), text(c)] for c in tips]))
                    if key == 'teams':
                        team_keys = set()
                        for tm in [c for c in mine if c['kind'] == 'team']:
                            team_keys.add(tm['key'])
                            rows = [[t['members'], ' + '.join(t['or_'].join(fill(x, lang, link=True) for x in sl) for sl in tm['members'])]]
                            if tm.get('note'):
                                rows.append([t['note'], fill(tm['note'][lang], lang)])
                            rows += [rotation(r) for r in mine if r['kind'] == 'rotation' and r.get('team') == tm['key']]
                            got += [f"### {fill(tm['label'][lang], lang)}", '', table([cell(), head(s)], rows)]
                        # Rotations of no team on this page (a cold start, a variant): one table, a row each.
                        loose = [r for r in mine if r['kind'] == 'rotation' and r.get('team') not in team_keys]
                        if loose:
                            got.append(table([cell(), head(s)], [rotation(r) for r in loose]))
                if got:
                    body += [f'## {t[key]}', ''] + got
            return body

        def topic_words(cs):
            ks = [k for k in TOPICS if any((part_of(c) == k) or (k == 'role' and c['kind'] == 'tier')
                                           or (k == 'build' and c['kind'] == 'build' and (c.get('skills') or c.get('dupes'))) for c in cs)]
            return [t['w_' + k] for k in ks]

        def fit(fmt, words, **kw):
            """The description with as many topic words as fit in DESC_MAX, in topic order."""
            for k in range(len(words), 0, -1):
                d = fmt.format(topics=t['sep'].join(words[:k]), **kw)
                if len(d) <= DESC_MAX[lang]:
                    return d
            return fmt.format(topics=words[0] if words else '', **kw)

        # ---- character pages
        for slug in chars:
            cs = [c for c in view if c['subject'] == slug and c['kind'] != 'tier'] + [c for c in tiers if c['subject'] == slug]
            srcs = srcs_of(cs)
            used[slug] = srcs
            corner = [f'[{names.char_name(slug, lang)}](/{p}characters/{slug}/)']
            body = parts(cs, corner)
            name = names.char_name(slug, lang)
            n = len(srcs)
            desc = fit(t['desc'], topic_words(cs), name=name, n=n, s='' if n == 1 else 's', platforms=plats(srcs))
            write(f'{slug}.md', front(page_title(slug, lang), desc, applies(srcs), caveat(t['caveat'], srcs), srcs, aliases(slug)), '\n'.join(body))

        # ---- beginner page
        if 'beginner' in pages:
            cs = [c for c in view if c['subject'] == 'beginner']
            srcs = srcs_of(cs)
            used['beginner'] = srcs
            body = parts(cs, [''])
            n = len(srcs)
            desc = fit(t['bdesc'], topic_words(cs), n=n, s='' if n == 1 else 's', platforms=plats(srcs))
            write('beginner.md', front(page_title('beginner', lang), desc, applies(srcs), caveat(t['caveat'], srcs), srcs, aliases('beginner')), '\n'.join(body))

        # ---- tier list: one column per list in its own scale, rows in the character list's order
        if tiers:
            notes = [c for c in view if c['subject'] == 'tier-list']
            tsrcs = srcs_of(tiers)
            srcs = srcs_of(tiers + notes)
            used['tier-list'] = srcs
            # A row per character, and per form where a list rates the Detective's two forms apart.
            tier = {}
            for c in tiers:
                tier.setdefault((c['source'], row_of(c)), []).append(c)
            rows_keys = sorted({k[1] for k in tier}, key=lambda r: (names.order.index(r[0]), -1 if r[1] is None else r[1]))
            rows = []
            for r in rows_keys:
                el = names.elements[names.by_slug[r[0]]['element']][REC_LANG[lang]]
                rows.append([f'[{names.char_name(r[0], lang, r[1])}](/{p}characters/{r[0]}/)', el]
                            + [tier_cell(tier[(s['id'], r)]) if (s['id'], r) in tier else '—' for s in tsrcs])
            body = [f"## {t['by_char']}", '', table([t['character'], t['element']] + [head(s) for s in tsrcs], rows)]
            # Comparisons: the same end of the scale on lists by two independent creators or more.
            agree = []
            for end, word in ((0, t['top']), (-1, t['bottom'])):
                for r in rows_keys:
                    on = [s for s in tsrcs if any(c['value'] == s['scale'][end] for c in tier.get((s['id'], r), []))]
                    if len({s.get('group') or s['creator'] for s in on}) < 2:
                        continue
                    where = t['sep'].join(f"[{who(s)}]({s['url']}) {tier_cell(tier[(s['id'], r)], group=False)}" for s in on)
                    others = [s for s in tsrcs if s not in on and (s['id'], r) in tier]
                    rest = ''.join(t['steps'] + t['rest'].format(who=f"[{who(s)}]({s['url']})", v=tier_cell(tier[(s['id'], r)], group=False)) for s in others)
                    line = t['agree'].format(who=f'[{names.char_name(r[0], lang, r[1])}](/{p}characters/{r[0]}/)', colon=t['colon'], end=word, n=len(on), where=where)
                    agree.append(f"- {line}{rest}{t['end'].strip()}")
            if agree:
                body += [f"## {t['same']}", '', *agree, '']
            body += [f"## {t['lists']}", '', table([t['creator'], t['server'], t['scale'], t['conditions']],
                                                   [[head(s), server(s), ' > '.join(s['scale']), f"「{s['conditions']}」" if s.get('conditions') else '—'] for s in tsrcs])]
            if notes:
                body += [f"## {t['notes']}" if ln.startswith('## ') else ln for ln in parts(notes, [])]
            k = len({s.get('group') or s['creator'] for s in tsrcs})
            m = len({r[0] for r in rows_keys})
            desc = t['tdesc'].format(k=k, ks='' if k == 1 else 's', m=m, platforms=plats(tsrcs))
            write('tier-list.md', front(page_title('tier-list', lang), desc, applies(srcs), caveat(t['tcaveat'], srcs), srcs, aliases('tier-list')), '\n'.join(body))

        # ---- index: the guide pages, then the guide videos shown
        isrcs = sorted({s['id']: s for pg in pages for s in used[pg]}.values(), key=lambda s: (s['published'], s['id']))
        body = [f"## {t['guides']}", ''] + [f'- [{page_title(pg, lang)}](/{p}community/{pg}/)' for pg in pages] + ['']
        vrows = []
        for s in isrcs:
            on = t['sep'].join(f'[{page_title(pg, lang)}](/{p}community/{pg}/)' for pg in pages if s in used[pg])
            vrows.append([who(s), f"[{s['title']}]({s['url']})", s['published'], server(s), t['vword'].format(v=s['version']), on])
        body += [f"## {t['videos']}", '', table([t['creator'], t['video'], t['published'], t['server'], t['version'], t['pages']], vrows)]
        bits = ([t['idx_tier']] if tiers else []) + ([t['idx_beginner']] if 'beginner' in pages else []) \
            + ([t['idx_chars'].format(n=len(chars), s='' if len(chars) == 1 else 's')] if chars else [])
        v = len(isrcs)
        desc = t['idx_desc'].format(v=v, vs='' if v == 1 else 's', platforms=plats(isrcs), parts=t['sep'].join(bits))
        idx_aliases = list(dict.fromkeys([T[lg]['section'] for lg in LANGS] + INDEX_ALIASES))
        write('index.md', front(t['section'], desc, applies(isrcs), caveat(t['idx_caveat'], isrcs), isrcs, idx_aliases), '\n'.join(body))

    allsrc = {s['id']: s for pg in pages for s in used[pg]}
    home_rows(dict(n=len(chars), v=len(allsrc), platforms=sorted({s['platform'] for s in allsrc.values()})))
    guides_file.write_text(json.dumps(pages) + '\n')
    names.save()
    print(f'community: {len(pages)} guide page(s) and the index in {len(LANGS)} languages, from {len(view)} of {len(claims)} claims')


def home_rows(info):
    """Keep one row linking /community/ in each hand-written home page, after the versions or systems row (the
    sections' order: AGENTS.md); none without the section."""
    for lang in LANGS:
        f = DOCS / PREFIX[lang] / 'index.md'
        if not f.exists():
            continue
        lines = f.read_text(encoding='utf-8').split('\n')
        link = f'(/{PREFIX[lang]}community/)'
        lines = [ln for ln in lines if not (ln.startswith('| [') and link in ln)]
        if info:
            t = T[lang]
            n, v = info['n'], info['v']
            cell = t['home'].format(n=n, s='' if n == 1 else 's', v=v, vs='' if v == 1 else 's', platforms=t['sep'].join(info['platforms']))
            row = f'| [{HOME_LABEL[lang]}]{link} | {cell} |'
            at_ = max((i for i, ln in enumerate(lines) if ln.startswith('| [') and any(f'(/{PREFIX[lang]}{s}/)' in ln for s in ('versions', 'systems'))), default=None)
            if at_ is None:
                die(f'{f}: no versions or systems row to put the community row after')
            lines.insert(at_ + 1, row)
        f.write_text('\n'.join(lines), encoding='utf-8')


def main():
    args = sys.argv[1:]
    if args[:1] == ['--check']:
        if len(args) not in (2, 4) or (len(args) == 4 and args[2] != '--sources'):
            die('usage: build_community.py --check <claims.json or folder> [--sources <sources.json>]')
        sys.exit(check(args[1], args[3] if len(args) == 4 else None))
    rec = REC
    if args[:1] == ['--records']:
        if len(args) != 2:
            die('usage: build_community.py --records <dir>')
        rec = Path(args[1]).resolve()
    elif args:
        die(f'unknown arguments {args}')
    build(rec)


if __name__ == '__main__':
    main()
