# 도쿄 23구 화장실 데이터 만들기
# 사용법:
#   1) curl --data-urlencode "data@query.overpassql" https://overpass-api.de/api/interpreter -o osm.json
#   2) python build_data.py osm.json      -> ../data.js 생성
import json, math, re, sys, os, datetime

SRC = sys.argv[1] if len(sys.argv) > 1 else 'osm.json'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data.js')

els = json.load(open(SRC, encoding='utf-8'))['elements']
# 돈키호테는 대부분 shop=variety_store 라서 따로 받은 것을 합친다 (donki.overpassql -> donki.json)
_dk = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'donki.json')
if os.path.exists(_dk):
    _seen = {(e['type'], e['id']) for e in els}
    els += [e for e in json.load(open(_dk, encoding='utf-8'))['elements'] if (e['type'], e['id']) not in _seen]
DONKI = r'ドン・?キホーテ|Don Quijote'
DONKI_NO = r'essence|ピカソ|Picasso'   # 작은 매장 형태는 뺀다

def ll(e):
    if 'lat' in e: return e['lat'], e['lon']
    c = e.get('center')
    return (c['lat'], c['lon']) if c else (None, None)

# 중국어 간체자만 쓰는 글자(일본어에는 없는 글자)가 들어 있으면 잘못 들어간 데이터로 본다
HANS = set('卫厕间罗红旗连锁宜佳蜂态')
def chinese(s): return bool(s) and any(ch in HANS for ch in s)

# ---------- 역 ----------
stations = []
for e in els:
    t = e.get('tags', {})
    if t.get('railway') != 'station' or not t.get('name'): continue
    lat, lon = ll(e)
    ja = re.sub(r'駅$', '', t.get('name:ja') or t['name'])
    ko = t.get('name:ko') or ''
    en = t.get('name:en') or t.get('name:ja-Latn') or ''
    ko = re.sub(r'역$', '', ko.split(' ')[0]) if ko else ''
    stations.append(dict(ja=ja, ko=ko, en=en, lat=lat, lon=lon))

# 같은 이름 역(노선별로 따로 등록됨)은 600m 안이면 하나로 합치고, 한국어 이름은 있는 것끼리 공유
merged = []
for s in stations:
    for m in merged:
        if m['ja'] == s['ja'] and abs(m['lat']-s['lat']) < 0.006 and abs(m['lon']-s['lon']) < 0.007:
            m['ko'] = m['ko'] or s['ko']; m['en'] = m['en'] or s['en']
            m['n'] += 1; m['lat'] += (s['lat']-m['lat'])/m['n']; m['lon'] += (s['lon']-m['lon'])/m['n']
            break
    else:
        merged.append(dict(s, n=1))
# 한국어 이름이 다른 역에는 있으면 같은 일본어 이름끼리 나눠 쓴다
kobyja = {m['ja']: m['ko'] for m in merged if m['ko']}
for m in merged: m['ko'] = m['ko'] or kobyja.get(m['ja'], '')
stations = merged

# ---------- 로마자 역 이름 -> 한글 (외래어 표기법: 첫소리 가/다, 가운데 카/타, 장음 생략) ----------
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG = ['ㅏ','ㅐ','ㅑ','ㅒ','ㅓ','ㅔ','ㅕ','ㅖ','ㅗ','ㅘ','ㅙ','ㅚ','ㅛ','ㅜ','ㅝ','ㅞ','ㅟ','ㅠ','ㅡ','ㅢ','ㅣ']
JONG = ['', 'ㄱ','ㄲ','ㄳ','ㄴ','ㄵ','ㄶ','ㄷ','ㄹ','ㄺ','ㄻ','ㄼ','ㄽ','ㄾ','ㄿ','ㅀ','ㅁ','ㅂ','ㅄ','ㅅ','ㅆ','ㅇ','ㅈ','ㅊ','ㅋ','ㅌ','ㅍ','ㅎ']
def syl(c, v): return chr(0xAC00 + (CHO.index(c)*21 + JUNG.index(v))*28)
def addjong(s, j): return chr(ord(s) + JONG.index(j))
V = {'a':'ㅏ','i':'ㅣ','u':'ㅜ','e':'ㅔ','o':'ㅗ'}
YV = {'a':'ㅑ','u':'ㅠ','o':'ㅛ','e':'ㅖ'}
# 자음: (첫소리, 가운데)
C = {'k':('ㄱ','ㅋ'),'g':('ㄱ','ㄱ'),'s':('ㅅ','ㅅ'),'z':('ㅈ','ㅈ'),'t':('ㄷ','ㅌ'),'d':('ㄷ','ㄷ'),
     'n':('ㄴ','ㄴ'),'h':('ㅎ','ㅎ'),'b':('ㅂ','ㅂ'),'p':('ㅍ','ㅍ'),'m':('ㅁ','ㅁ'),'r':('ㄹ','ㄹ'),
     'j':('ㅈ','ㅈ'),'f':('ㅎ','ㅎ'),'w':('ㅇ','ㅇ'),'y':('ㅇ','ㅇ'),'ch':('ㅈ','ㅊ'),'sh':('ㅅ','ㅅ'),'ts':('ㅆ','ㅆ')}
import unicodedata
def romaji_ko(word, first=True):
    w = unicodedata.normalize('NFD', word.lower())
    w = ''.join(ch for ch in w if not unicodedata.combining(ch))
    w = re.sub(r'[^a-z]', '', w)
    w = re.sub(r'ou', 'o', w); w = re.sub(r'oo', 'o', w); w = re.sub(r'uu', 'u', w)
    out = []; i = 0
    while i < len(w):
        rest = w[i:]
        # 받침 ㅅ (촉음) / ㄴ (ん)
        if len(rest) > 1 and rest[0] == rest[1] and rest[0] not in 'aeioun' or rest.startswith('tch'):
            if not out: return None
            out[-1] = addjong(out[-1], 'ㅅ'); i += 1; continue
        if (rest[0] == 'n' and (len(rest) == 1 or rest[1] not in 'aeiouy')) or \
           (rest[0] == 'm' and len(rest) > 1 and rest[1] in 'bpm'):
            if not out: return None
            out[-1] = addjong(out[-1], 'ㄴ'); i += 1; first = False; continue
        m = re.match(r'(ch|sh|ts|[kgsztdnhbpmrjfwy])?(y)?([aeiou])', rest)
        if not m: return None
        c, y, v = m.groups()
        if c in ('ch', 'sh', 'j') and not y:  # chi/shi/ji + 이중모음은 ya/yu/yo 처럼
            vv = {'a':'ㅑ','u':'ㅠ','o':'ㅛ','e':'ㅔ','i':'ㅣ'}[v] if c != 'j' or True else None
            if c in ('ch','j'): vv = {'a':'ㅏ','u':'ㅜ','o':'ㅗ','e':'ㅔ','i':'ㅣ'}[v]
            if c == 'sh': vv = {'a':'ㅑ','u':'ㅠ','o':'ㅛ','e':'ㅖ','i':'ㅣ'}[v]
        elif y:
            if v not in YV: return None
            vv = YV[v]
        elif c == 'y':
            if v not in YV: return None
            vv = YV[v]; c = None
        elif c == 'w':
            vv = 'ㅘ' if v == 'a' else V[v]; c = None
        else:
            vv = V[v]
        if c == 's' and v == 'u': vv = 'ㅡ'
        if c == 'z' and v == 'u': vv = 'ㅡ'
        if c == 'ts' and v == 'u': vv = 'ㅡ'
        if c is None: cho = 'ㅇ'
        else: cho = C[c][0 if first else 1]
        out.append(syl(cho, vv)); first = False
        i += m.end()
    return ''.join(out) if out else None

def to_hangul(name):
    if not name: return ''
    parts = re.split(r'[\s\-]+', name.strip())
    res = []
    for n, p in enumerate(parts):
        k = romaji_ko(p, n == 0)
        if k is None: return ''
        res.append(k)
    return ''.join(res)

auto = 0
for m in merged:
    if not m['ko']:
        k = to_hangul(m['en'])
        if k: m['ko'] = k; auto += 1

def dist(a1, o1, a2, o2):
    x = (o2-o1) * math.cos(math.radians((a1+a2)/2)) * 111320
    y = (a2-a1) * 110540
    return math.hypot(x, y)

grid = {}
for i, s in enumerate(stations):
    grid.setdefault((int(s['lat']*50), int(s['lon']*50)), []).append(i)
def nearest_station(lat, lon):
    best, bd = -1, 1e9
    gy, gx = int(lat*50), int(lon*50)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            for i in grid.get((gy+dy, gx+dx), []):
                d = dist(lat, lon, stations[i]['lat'], stations[i]['lon'])
                if d < bd: best, bd = i, d
    return best, bd

# ---------- 운영시간 ----------
def hours(t):
    oh = (t.get('opening_hours') or '').strip().rstrip(';').strip()
    if not oh: return None
    if oh == '24/7': return '24'
    m = re.fullmatch(r'(?:Mo-Su(?:,PH)?\s+)?(\d\d):(\d\d)-(\d\d):(\d\d)', oh)
    if m:
        a, b, c, d = map(int, m.groups())
        return [a*60+b, c*60+d]
    return oh  # 복잡한 형식은 글자 그대로 보여준다

# ---------- 편의점 브랜드 ----------
BRANDS = [
    (r'LAWSON STORE 100|ローソンストア100', '로손 스토어 100'),
    (r'NATURAL LAWSON|ナチュラルローソン', '내추럴 로손'),
    (r'LAWSON|ローソン', '로손'),
    (r'7-ELEVEN|7-Eleven|セブン-イレブン|セブンイレブン', '세븐일레븐'),
    (r'FamilyMart|ファミリーマート', '패밀리마트'),
    (r'MINISTOP|ミニストップ', '미니스톱'),
    (r'NewDays', '뉴데이즈'),
    (r'Daily YAMAZAKI|デイリーヤマザキ', '데일리 야마자키'),
    (r'ヤマザキショップ|YAMAZAKI SHOP', '야마자키 숍'),
    (r'スリーエフ', '스리에프'),
    (r'ポプラ|POPLAR', '포플러'),
    (r'セイコーマート|Seicomart', '세이코마트'),
]
STRIP = re.compile(r'^(LAWSON STORE 100|ローソンストア100|NATURAL LAWSON|ナチュラルローソン|LAWSON\+スリーエフ|LAWSON|ローソン|7-ELEVEN|7-Eleven|セブン-イレブン|セブンイレブン|FamilyMart|ファミリーマート|MINISTOP|ミニストップ|NewDays|Daily YAMAZAKI|デイリーヤマザキ|ヤマザキショップ|スリーエフ)\s*')

# ---------- 관공서 ----------
GOV = r'区役所|出張所|区民事務所|総合支所|支所$|区民センター|地域センター|都庁|行政サービス'
GOV_NO = r'法務局|税関|気象|国道|整備局|清掃|土木|国土交通|児童館|高齢者'
# 구 이름을 구글 번역이 한자 뜻으로 읽어 버리는 것 바로잡기, 영어 괄호 빼기
GOV_FIX = [(r'대전구', '오타구'), (r'카츠\s*시카\s*구', '가쓰시카구'), (r'토시마구', '도시마구'), (r'스미다 구청', '스미다구청'),
           (r'(\S+구) 관공서 ', r'\1청 '), (r'(\S+구) 관공서$', r'\1청'), (r'\s*\([^)]*[A-Za-z][^)]*\)', ''), (r'\s{2,}', ' ')]
def gov_ko(k):
    for a, b in GOV_FIX: k = re.sub(a, b, k)
    return k.strip()

# ---------- 마트 (화장실이 있는 큰 슈퍼) ----------
# 손님 화장실이 거의 없는 작은 매장 형태는 뺀다
MINI = r'まいばすけっと|miniピアゴ|ミニピアゴ'
MARTS = sorted([
    ('マルエツ', '마루에쓰'), ('ライフ', '라이프'), ('サミット', '서밋'), ('成城石井', '세이조이시이'), ('西友', '세이유'),
    ('オーケー', '오케이'), ('OK', '오케이'), ('業務スーパー', '업무 슈퍼'), ('Big-A', '빅에이'), ('東急ストア', '도큐 스토어'),
    ('アコレ', '아코레'), ('オリンピック', '올림픽'), ('肉のハナマサ', '니쿠노 하나마사'), ('コモディイイダ', '코모디 이이다'),
    ('comodi-iida', '코모디 이이다'), ('オオゼキ', '오제키'), ('いなげや', '이나게야'), ('PEACOCK', '피콕'), ('ピーコック', '피콕'),
    ('イトーヨーカドー', '이토요카도'), ('東武ストア', '도부 스토어'), ('イオン', '이온'), ('AEON', '이온'), ('コープ', '코프'),
    ('co-op', '코프'), ('CO-OP', '코프'), ('ジェーソン', '제이슨'), ('ベルクス', '베르크스'), ('ベルク', '베르크'),
    ('Santoku', '산토쿠'), ('三徳', '산토쿠'), ('ダイエー', '다이에'), ('MEGAドン・キホーテ', '메가 돈키호테'), ('ドン・キホーテUNY', '돈키호테 UNY'), ('ドン・キホーテ', '돈키호테'), ('ドンキホーテ', '돈키호테'), ('ヨークマート', '요크마트'),
    ('ヨークフーズ', '요크푸즈'), ('赤札堂', '아카후다도'), ("Bio C' Bon", '비오세봉'), ('ピアゴ', '피아고'), ('文化堂', '분카도'),
    ('マルマンストア', '마루만 스토어'), ('アタック', '어택'), ('カズン', '카즌'), ('ワイズマート', '와이즈마트'),
    ('みらべる', '미라베루'), ('スーパーバリュー', '슈퍼밸류'), ('よしや', '요시야'), ('大黒屋', '다이코쿠야'),
    ('リブレ京成', '리브레 게이세이'), ('グルメシティ', '구르메 시티'), ('Odakyu OX', '오다큐 OX'), ('フジ', '후지'),
    ('ココスナカムラ', '코코스 나카무라'), ('ヤマイチ', '야마이치'), ('明治屋', '메이지야'), ('マックスバリュ', '맥스밸류'),
    ('MaxValu', '맥스밸류'), ('紀ノ国屋', '기노쿠니야'), ('京王ストア', '게이오 스토어'), ('丸正', '마루쇼'), ('マルショウ', '마루쇼'),
    ('Olympic', '올림픽'), ('トップ', '톱'), ('信濃屋', '시나노야'), ('ザ・ガーデン', '더 가든'), ('クイーンズ伊勢丹', '퀸즈 이세탄'),
    ('ナショナル麻布', '내셔널 아자부'), ('ロピア', '로피아'), ('ヤオコー', '야오코'), ('コストコ', '코스트코'), ('LIFE', '라이프'), ('YORK FOODS', '요크푸즈'), ('YORK MART', '요크마트'), ('SEIYU', '세이유'), ('Summit', '서밋'), ('Maruetsu', '마루에쓰'),
], key=lambda x: -len(x[0]))

BAD_NAMES = {'改札内', '改札外', '南改札', '北改札', '東改札', '西改札', 'Public toilets', 'Public Toilets', 'toilets', 'Toilets', 'トイレ', '公衆トイレ', '公衆便所', 'だれでもトイレ'}

toilets, skipped = [], {'중국어 데이터': 0, '출입 금지': 0}
for e in els:
    t = e.get('tags', {})
    lat, lon = ll(e)
    if lat is None: continue
    if t.get('amenity') == 'toilets':
        if chinese(t.get('name')): skipped['중국어 데이터'] += 1; continue
        if t.get('access') in ('private', 'no'): skipped['출입 금지'] += 1; continue
        if re.search(r'災害|マンホール|仮設', t.get('name', '')) or t.get('portable') == 'yes':
            skipped['재해용·임시'] = skipped.get('재해용·임시', 0) + 1; continue
        f = 0
        if t.get('fee') == 'yes': f |= 2
        if t.get('wheelchair') in ('yes', 'designated') or t.get('toilets:wheelchair') == 'yes': f |= 4
        if t.get('changing_table') in ('yes', 'limited'): f |= 8
        if t.get('ostomate') == 'yes' or t.get('toilets:ostomate') == 'yes': f |= 64
        if t.get('access') == 'customers': f |= 32
        if t.get('male') == 'yes' and t.get('female') == 'yes': f |= 128
        elif t.get('unisex') == 'yes': f |= 256
        txt = ' '.join(t.get(k, '') for k in ('name', 'description', 'note', 'location'))
        if '改札内' in txt: f |= 512
        elif '改札外' in txt: f |= 1024
        h = hours(t)
        if h == '24': f |= 16
        name = t.get('name:ja') or t.get('name') or ''
        if name in BAD_NAMES: name = ''
        rec = dict(k='t', lat=lat, lon=lon, f=f, ja=name, h=h, lv=t.get('level', ''))
        toilets.append(rec)
    elif (t.get('amenity') in ('townhall', 'community_centre') or t.get('office') == 'government') and re.search(GOV, t.get('name', '')) and not re.search(GOV_NO, t.get('name', '')):
        # 관공서: 구청, 출장소, 구민센터처럼 누구나 들어가 화장실을 쓸 수 있는 곳만
        if t.get('access') in ('private', 'no'): continue
        h = hours(t)
        toilets.append(dict(k='g', lat=lat, lon=lon, f=16 if h == '24' else 0, ja=t['name'], ko='', h=None if h == '24' else h, lv=''))
    elif t.get('shop') == 'supermarket' or (t.get('shop') and re.search(DONKI, t.get('name', '') + ' ' + t.get('brand', ''))):
        b = t.get('brand', ''); n = t.get('name', '')
        if re.search(DONKI_NO, n): skipped['작은 마트'] = skipped.get('작은 마트', 0) + 1; continue
        if chinese(b) or chinese(n) or t.get('toilets') == 'no': continue
        if re.search(MINI, b + ' ' + n): skipped['작은 마트'] = skipped.get('작은 마트', 0) + 1; continue
        ko, hit = '', ''
        for k_, v_ in MARTS:
            if k_.lower() in (b + ' ' + n).lower(): ko, hit = v_, k_; break
        if not ko: skipped['이름 모르는 마트'] = skipped.get('이름 모르는 마트', 0) + 1; continue
        branch = re.sub(re.escape(hit), '', n, flags=re.I).strip()
        branch = re.sub(r'^(ストア|スーパー)\s*', '', branch).strip()
        if not branch and t.get('branch'): branch = t['branch']
        h = hours(t)
        f = 16 if h == '24' else 0
        if t.get('toilets') == 'yes': f |= 2048
        toilets.append(dict(k='m', lat=lat, lon=lon, f=f, ja=branch if ko else n, ko=ko, h=None if h == '24' else h, lv=''))
    elif t.get('shop') == 'convenience':
        b = t.get('brand', '') ; n = t.get('name', '')
        if chinese(b) or chinese(n): skipped['중국어 데이터'] += 1; continue
        ko = ''
        for pat, k in BRANDS:
            if re.search(pat, b) or re.search(pat, n): ko = k; break
        branch = STRIP.sub('', n).strip()
        if branch == n and ko: branch = ''
        h = hours(t)
        f = 0
        if h in (None, '24'): f |= 16  # 일본 편의점은 거의 24시간. 다른 시간이 적혀 있을 때만 예외
        if not ko and not n: ko = ''
        toilets.append(dict(k='c', lat=lat, lon=lon, f=f, ja=branch if ko else n, ko=ko, h=None if h == '24' else h, lv=''))

# 같은 곳이 두 번 들어간 것(점 + 건물 모양 등)은 15m 안이면 하나로 합친다
keep, cells, dup = [], {}, 0
for r in toilets:
    key = (int(r['lat'] * 3000), int(r['lon'] * 3000))
    found = None
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            for o in cells.get((key[0]+dy, key[1]+dx), []):
                if o['k'] == r['k'] and o.get('ko', '') == r.get('ko', '') and dist(o['lat'], o['lon'], r['lat'], r['lon']) < 15:
                    found = o; break
    if found:
        found['f'] |= r['f']
        if r['f'] & 2 == 0 and found['f'] & 2 and r['k'] == 't': pass
        found['ja'] = found['ja'] or r['ja']; found['h'] = found['h'] or r['h']; found['lv'] = found['lv'] or r['lv']
        dup += 1
    else:
        keep.append(r); cells.setdefault(key, []).append(r)
toilets = keep
skipped['겹친 것'] = dup

# ---------- 공원 안 화장실이면 공원 이름을 붙인다 (parks.json 이 있을 때) ----------
PARKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parks.json')
def pip(lat, lon, poly):
    inside = False; j = len(poly) - 1
    for i in range(len(poly)):
        yi, xi = poly[i]; yj, xj = poly[j]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-15) + xi: inside = not inside
        j = i
    return inside
def edge_dist(lat, lon, poly):
    best = 1e9
    for i in range(len(poly) - 1):
        a1, o1 = poly[i]; a2, o2 = poly[i+1]
        kx = math.cos(math.radians(lat)) * 111320; ky = 110540
        px, py = (lon-o1)*kx, (lat-a1)*ky; vx, vy = (o2-o1)*kx, (a2-a1)*ky
        L = vx*vx + vy*vy
        t = 0 if L == 0 else max(0, min(1, (px*vx + py*vy) / L))
        best = min(best, math.hypot(px - t*vx, py - t*vy))
    return best
def clean_park(n):
    return re.sub(r'^(東京都立|都立|[^\s]{1,4}区立|区立)\s*', '', n).strip()
parks = []
if os.path.exists(PARKS):
    for e in json.load(open(PARKS, encoding='utf-8'))['elements']:
        name = e.get('tags', {}).get('name')
        if not name or chinese(name): continue
        rings = []
        if e['type'] == 'way' and e.get('geometry'):
            rings.append([(g['lat'], g['lon']) for g in e['geometry']])
        elif e['type'] == 'relation':
            for m in e.get('members', []):
                if m.get('role') == 'outer' and m.get('geometry'):
                    rings.append([(g['lat'], g['lon']) for g in m['geometry']])
        for ring in rings:
            if len(ring) < 4: continue
            las = [p[0] for p in ring]; los = [p[1] for p in ring]
            area = (max(las)-min(las)) * (max(los)-min(los))
            parks.append(dict(name=clean_park(name), ring=ring, bb=(min(las), max(las), min(los), max(los)), area=area,
                              ko=e['tags'].get('name:ko', '')))
    pgrid = {}
    for i, p in enumerate(parks):
        for gy in range(int(p['bb'][0]*200), int(p['bb'][1]*200)+1):
            for gx in range(int(p['bb'][2]*200), int(p['bb'][3]*200)+1):
                pgrid.setdefault((gy, gx), []).append(i)
    inpark = 0
    for r in toilets:
        if r['k'] != 't': continue
        cand = set()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                cand.update(pgrid.get((int(r['lat']*200)+dy, int(r['lon']*200)+dx), []))
        best = None
        for i in cand:
            p = parks[i]
            if not (p['bb'][0]-0.0003 < r['lat'] < p['bb'][1]+0.0003 and p['bb'][2]-0.0004 < r['lon'] < p['bb'][3]+0.0004): continue
            if pip(r['lat'], r['lon'], p['ring']) or edge_dist(r['lat'], r['lon'], p['ring']) < 20:
                if best is None or p['area'] < best['area']: best = p
        if best: r['park'] = best; inpark += 1
    skipped['공원 안 화장실'] = inpark

# ---------- 일본어 이름 -> 한국어 (구글 번역, 결과는 ko_cache.json 에 저장해서 다시 안 물어봄) ----------
import urllib.request, urllib.parse
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ko_cache.json')
cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
def gtx(lines):
    data = urllib.parse.urlencode({'q': '\n'.join(lines)}).encode()
    req = urllib.request.Request('https://translate.googleapis.com/translate_a/single?client=gtx&sl=ja&tl=ko&dt=t', data=data,
                                 headers={'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8'})
    res = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8'))
    out = ''.join(seg[0] for seg in res[0] if seg[0]).split('\n')
    return out
def translate_all(words):
    todo = [w for w in dict.fromkeys(words) if w and w not in cache]
    for i in range(0, len(todo), 60):
        chunk = todo[i:i+60]
        try:
            out = gtx(chunk)
            if len(out) != len(chunk): out = [gtx([w])[0] for w in chunk]
        except Exception as ex:
            print('번역 실패', ex); break
        for w, k in zip(chunk, out): cache[w] = k.strip()
    json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
def ko_toilet_title(ko):
    if not ko or re.search(r'[぀-ヿ一-鿿]', ko): return ''   # 번역이 안 된 한자/가나가 남으면 쓰지 않음
    ko = re.sub(r'\s*(공중\s*화장실|공중\s*변소|공공\s*화장실|공중\s*화장|화장실|변소|수세식|손\s*세척소|세면소)\s*$', '', ko).strip()
    return (ko + ' 화장실') if ko else ''
own = [r['ja'] for r in toilets if r['k'] == 't' and r['ja']]
pk = [r['park']['name'] for r in toilets if r['k'] == 't' and r.get('park') and not r['ja'] and not r['park']['ko']]
gov = [r['ja'] for r in toilets if r['k'] == 'g']
translate_all(own + pk + gov)
for r in toilets:
    if r['k'] == 'g':
        k = cache.get(r['ja'], '')
        if k and not re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', k): r['ko'] = gov_ko(k)
for r in toilets:
    if r['k'] != 't': continue
    if r['ja'] and ko_toilet_title(cache.get(r['ja'], '')):
        r['ko'] = ko_toilet_title(cache[r['ja']])
    elif r.get('park'):
        p = r['park']; k = ko_toilet_title(p['ko'] or cache.get(p['name'], ''))
        if k:
            r['ko'] = k
            if not r['ja']: r['ja'] = p['name']

# 역 정보 붙이기
# 공중화장실을 '지하철 역' 과 '공원 근처'(공원, 길가 등 나머지) 로 나눈다
def neg_level(lv):
    try: return float(str(lv).split(';')[0]) < 0
    except ValueError: return False
nst = 0
for r in toilets:
    i, d = nearest_station(r['lat'], r['lon'])
    r['s'] = i if d < 1500 else -1
    if r['k'] != 't': continue
    gate = r['f'] & (512 | 1024) or re.search(r'駅|改札', r['ja'] or '')
    if gate or (not r.get('park') and (d <= 120 or (neg_level(r['lv']) and d <= 300))):
        r['k'] = 's'; nst += 1
        st = stations[i]
        r['ko'] = (st['ko'] or st['ja']) + '역 화장실'
skipped['역 화장실로 분류'] = nst

# 도쿄 23구의 역에는 거의 다 화장실이 있다 -> 지도 데이터에 역 화장실이 없는 역은 역 자리에 하나 넣어 준다 (플래그 4096 = 기본값으로 넣은 것)
added = 0
for i, st in enumerate(stations):
    if any(r['k'] == 's' and dist(st['lat'], st['lon'], r['lat'], r['lon']) < 250 for r in toilets): continue
    toilets.append(dict(k='s', lat=st['lat'], lon=st['lon'], f=4096, ja='', ko=(st['ko'] or st['ja']) + '역 화장실', h=None, lv='', s=i))
    added += 1
skipped['역 화장실 기본으로 추가'] = added

# 압축된 형태로 쓰기
st_out = [[s['ko'], s['ja'], s['en'], round(s['lat'], 5), round(s['lon'], 5)] for s in stations]
pl_out = []
for r in toilets:
    row = [{'t': 0, 'c': 1, 'm': 2, 's': 3, 'g': 4}[r['k']], round(r['lat'], 5), round(r['lon'], 5), r['f'], r['s'], r['ja']]
    extra = [r.get('ko', ''), r['h'] if r['h'] is not None else 0, r['lv']]
    while extra and extra[-1] in ('', 0, None): extra.pop()
    pl_out.append(row + extra if extra else row)

today = datetime.date.today().isoformat()
with open(OUT, 'w', encoding='utf-8') as fp:
    fp.write('// OpenStreetMap 데이터 (c) OpenStreetMap contributors, ODbL. 만든 날: %s\n' % today)
    fp.write('// P: [종류(0 화장실,1 편의점), 위도, 경도, 플래그, 가까운역, 일본어이름, 한국어브랜드, 시간, 층]\n')
    fp.write('window.DATA_DATE=%s;\n' % json.dumps(today))
    fp.write('window.ST=%s;\n' % json.dumps(st_out, ensure_ascii=False, separators=(',', ':')))
    fp.write('window.P=%s;\n' % json.dumps(pl_out, ensure_ascii=False, separators=(',', ':')))

print('역', len(stations), '(한국어 이름', sum(1 for s in stations if s['ko']), ', 그중 로마자에서 자동 변환', auto, ')')
print('관공서', sum(1 for r in toilets if r['k'] == 'g'), '공원 근처', sum(1 for r in toilets if r['k'] == 't'), '역', sum(1 for r in toilets if r['k'] == 's'), '편의점', sum(1 for r in toilets if r['k'] == 'c'), '마트', sum(1 for r in toilets if r['k'] == 'm'), '(이름 모르는 마트', sum(1 for r in toilets if r['k'] == 'm' and not r['ko']), ')')
print('뺀 것', skipped, '파일 크기', os.path.getsize(OUT)//1024, 'KB')
