"""Resolve branch-specific records without writing to the source atlas."""
from pathlib import Path
from urllib.parse import quote, urlparse
from dataclasses import dataclass
import json
from fieldnotes import CITIES, PLANS, EXTRAS, SCRIPT

DIR = Path(__file__).resolve().parent
ROOT = DIR.parent
LEGACY = ROOT.parent / 'atlas2'
TEMP = DIR / 'tmp' / 'pdfs'
TEMP.mkdir(parents=True, exist_ok=True)
BOOK = DIR / 'Field-Guide.pdf'
DOC = {c:json.loads((ROOT/'final'/f'{c}.json').read_text(encoding='utf8')) for c in CITIES}
ROWS = {c:{r['key']:r for r in doc['rows']} for c,doc in DOC.items()}
CITY = {c:doc['meta']['city'] for c,doc in DOC.items()}
NATIVE = {c:doc['meta']['local'] if c!='sg' else '新加坡' for c,doc in DOC.items()}
EXTRA = {q.city:(n,q) for n,(_,_,items) in enumerate(EXTRAS,21) for q in items}
IDXM = {c:(3+i*2,4+i*2) for i,c in enumerate(CITIES)}
ALL = {c:[] for c in CITIES}
for n,p in enumerate(PLANS,3):
    ids = [k for k,_,_ in p.stops]
    assert n in IDXM[p.city]
    matches=[(i,r) for i,r in enumerate(DOC[p.city]['meta']['routes'],1) if r['ids']==ids]
    assert len(matches)==1 and matches[0][1]['title']==p.title, ('Check current route in final/',p.city,p.title,matches)
    p.atlas_no=matches[0][0]
    p.page=n
    p.rows=[ROWS[p.city][k] for k in ids]
    ALL[p.city].extend(p.rows)
    # Check the approved visit order against the corresponding staging file.
    lines=(ROOT/'staging'/f'{p.city}.walks.tsv').read_text(encoding='utf8').splitlines()
    assert any(l.split('\t')[0]==p.title and l.split('\t')[2].split()==ids for l in lines)
for c,(n,x) in EXTRA.items():
    x.row=ROWS[c][x.key]
    ALL[c].append(x.row)
    if x.start_label: assert x.row.get('start') and x.start_label in x.row['start']['label']
    assert {r['group'] for r in ALL[c]}==set('ASFRE'), (c,'all five categories')
    assert len({r['uid'] for r in ALL[c]})==len(ALL[c])
COUNT = sum(map(len,ALL.values()))

def check_access():
    reviewed=json.loads((DIR/'reviewed-access.json').read_text(encoding='utf8'))
    actual={r['uid']:r['access']['note'] for c in CITIES for r in ALL[c] if r.get('access')}
    changed=[uid for uid in sorted(reviewed.keys()|actual.keys()) if actual.get(uid)!=reviewed.get(uid)]
    assert not changed, ('Review changed date or entrance advice in fieldnotes.py and reviewed-access.json',changed)
    return sorted(reviewed)

def href(s):
    assert isinstance(s,str) and s.startswith(('https://','http://')),s
    assert urlparse(s).hostname and not any(ord(q)<32 for q in s)
    return quote(s, safe=":/?#[]@!$&'()*+,=%;~")

def nav(r):
    # AMap receives the atlas's GCJ-02 markers. Other cities use its Google Maps links.
    key='start' if r.get('start') else None
    return href((r[key] if key else r)['map'])

def source(r):
    # District-wide and guide landing pages can be less useful than the underlying listing.
    site=r.get('site')
    return href(site if site and r['key'] not in ('w31678',) else r['proof'][0]['url'])

def notice(r):
    return href(r['access']['link']) if r.get('access') else None

def source_label(r):
    host=urlparse(source(r)).hostname.removeprefix('www.')
    known={'you.ctrip.com':'Ctrip','tripadvisor.com':'Tripadvisor',
        'wanderlog.com':'Wanderlog','jalan.net':'Jalan','gotokyo.org':'Go Tokyo',
        'heatherwick.com':'Heatherwick','hilton.com':'Hilton','kkday.com':'KKday',
        'eyeshenzhen.com':'Eye Shenzhen','amazingshenzhen.com.cn':'Amazing Shenzhen',
        'travel.taipei':'Travel Taipei','discoverhongkong.com':'Discover HK',
        'gohk.gov.hk':'GoHK','visitsingapore.com':'Visit Singapore','nea.gov.sg':'NEA',
        'japan-guide.com':'Japan Guide','chinadiscovery.com':'China Discovery',
        'taipeitravelgeek.com':'Taipei Travel Geek'}
    if host in known:return known[host]
    return 'Visitor info'

def native_line(r):
    return r['native'] or { 'w1081425':'26 Upper Lascar Row', 'w397346':'56-58 Hollywood Road' }.get(r['key'],'')

def digest():
    import hashlib
    selected = [{k:r.get(k)for k in ('uid','name','native','group','category','map','access','site','start','why','note','lat','lon','pinnote','addr')}
                for c in CITIES for r in ALL[c]]
    selected.extend(source(r) for c in CITIES for r in ALL[c])
    return hashlib.sha256(json.dumps(selected,ensure_ascii=False,sort_keys=True).encode()).hexdigest()

