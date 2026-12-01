# 다국어 장소 이름 만들기: data.js(P, ST)를 읽어서 names.en.js / names.zh-CN.js / names.zh-TW.js 를 만든다
# 사용법: python build_i18n.py   (build_data.py 다음에 실행)
# 번역은 구글 무료 번역(gtx), 결과는 i18n_cache.json 에 저장해서 다시 묻지 않는다.
import json, os, re, time, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
src = open(os.path.join(ROOT, 'data.js'), encoding='utf-8').read()
ST = json.loads(re.search(r'window\.ST=(\[.*?\]);\n', src).group(1))
P = json.loads(re.search(r'window\.P=(\[.*?\]);\n', src).group(1))

CACHE = os.path.join(HERE, 'i18n_cache.json')
cache = json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
LANGS = {'en': 'en', 'zh-CN': 'zh-CN', 'zh-TW': 'zh-TW'}

def gtx(lines, tl):
    data = urllib.parse.urlencode({'q': '\n'.join(lines)}).encode()
    req = urllib.request.Request('https://translate.googleapis.com/translate_a/single?client=gtx&sl=ja&tl=%s&dt=t' % tl, data=data,
                                 headers={'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8'})
    res = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8'))
    return ''.join(seg[0] for seg in res[0] if seg[0]).split('\n')

def translate(words, lang):
    c = cache.setdefault(lang, {})
    todo = [w for w in dict.fromkeys(words) if w and w not in c]
    for i in range(0, len(todo), 50):
        chunk = todo[i:i + 50]
        for attempt in range(3):
            try:
                out = gtx(chunk, LANGS[lang])
                if len(out) != len(chunk): out = [gtx([w], LANGS[lang])[0] for w in chunk]
                break
            except Exception as ex:
                print('번역 다시 시도', lang, ex); time.sleep(3)
        else:
            break
        for w, t in zip(chunk, out): c[w] = t.strip()
        time.sleep(0.4)
    json.dump(cache, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return c

KANA = re.compile(r'[぀-ヿ]')
TOILET_JA = re.compile(r'\s*(公衆|公共)?\s*(トイレ|便所|化粧室|手洗所|お手洗い)\s*$')
def clean_ja(n):
    n = re.sub(r'^(東京都立|都立|[^\s]{1,4}区立|区立)\s*', '', n).strip()
    return TOILET_JA.sub('', n).strip()

# 공원·길가 화장실(종류 0)과 관공서(종류 4) 중 한국어 이름이 있는 것만 옮긴다 (한국어와 같은 기준)
need = {}
for i, r in enumerate(P):
    if r[0] in (0, 4) and len(r) > 6 and r[6] and r[5]:
        need[i] = clean_ja(r[5]) if r[0] == 0 else r[5]
st_ja = [s[1] + '駅' for s in ST if s[1]]

SUFFIX = {'en': ' Restroom', 'zh-CN': ' 公厕', 'zh-TW': ' 公廁'}
EN_TITLE = lambda s: re.sub(r"(^|[\s(])([a-z])", lambda m: m.group(1) + m.group(2).upper(), s)

import opencc
J2T, T2S, T2TW = opencc.OpenCC('jp2t'), opencc.OpenCC('t2s'), opencc.OpenCC('t2tw')
KJ = r'[一-鿿々]'
def ja_zh(n, lang):
    # 일본 한자 이름은 번역하지 않고 글자만 중국 글자로 바꾼다 (渋谷 -> 涩谷 / 澀谷). 가나가 남으면 구글 번역
    x = re.sub(r'(?<=' + KJ + r')[のノ](?=' + KJ + r')', '之', n)
    x = re.sub(r'(?<=' + KJ + r')[ヶケヵが](?=' + KJ + r')', '', x).replace('・', '·').replace('　', ' ')
    if KANA.search(x):
        g = cache.get('zh-CN', {}).get(n, '')
        if not g or KANA.search(g): return ''
        return g if lang == 'zh-CN' else T2TW.convert(opencc.OpenCC('s2t').convert(g))
    t = T2TW.convert(J2T.convert(x)).replace('澁', '澀')   # 대만은 澀谷
    return T2S.convert(J2T.convert(x)).replace('冢', '塚') if lang == 'zh-CN' else t   # 지명의 塚는 중국어 자료도 그대로 쓴다

for lang in LANGS:
    c = translate(list(need.values()) + st_ja, 'zh-CN' if lang != 'en' else 'en')
    # 역 이름: 영어는 지도 데이터 영어 이름, 중국어는 '○○駅' 번역에서 站 을 뗀다
    stn = []
    for s in ST:
        if lang == 'en':
            stn.append(s[2] or '')
        else:
            t = ja_zh(s[1], lang) if s[1] else ''
            stn.append('' if (not t or KANA.search(t)) else t)
    nm = [''] * len(P)
    for i, ja in need.items():
        t = c.get(ja, '') if lang == 'en' else ja_zh(ja, lang)
        if not t or KANA.search(t): continue
        if P[i][0] == 4:
            nm[i] = EN_TITLE(t) if lang == 'en' else t
        else:
            t = re.sub(r'\s*(public\s+)?(toilets?|restrooms?|lavatory|bathroom)\s*$', '', t, flags=re.I) if lang == 'en' else re.sub(r'\s*(公共)?(厕所|廁所|公厕|公廁|洗手间|洗手間|卫生间|衛生間)\s*$', '', t)
            if t: nm[i] = (EN_TITLE(t) if lang == 'en' else t) + SUFFIX[lang]
    # 종류 3(역 화장실)은 앱에서 역 이름으로 만든다
    # 역 검색용: 간체·번체 이름을 모두 넣어 어느 쪽으로 쳐도 찾게
    stx = ['|'.join(dict.fromkeys(filter(None, [ja_zh(x[1], 'zh-CN'), ja_zh(x[1], 'zh-TW')]))) if x[1] else '' for x in ST]
    out = os.path.join(ROOT, 'names.%s.js' % lang)
    with open(out, 'w', encoding='utf-8') as fp:
        fp.write('// 장소 이름 (%s). tools/build_i18n.py 로 만든다. 빈 칸은 앱이 알아서 만든다\n' % lang)
        fp.write('window.STN=%s;\n' % json.dumps(stn, ensure_ascii=False, separators=(',', ':')))
        fp.write('window.STX=%s;\n' % json.dumps(stx, ensure_ascii=False, separators=(',', ':')))
        fp.write('window.NM=%s;\n' % json.dumps(nm, ensure_ascii=False, separators=(',', ':')))
    print(lang, '역', sum(1 for x in stn if x), '/', len(stn), '장소', sum(1 for x in nm if x), '/', len(need), os.path.getsize(out) // 1024, 'KB')
