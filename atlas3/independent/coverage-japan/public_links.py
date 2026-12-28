from strong import *
from remainder import more
import urllib.parse as U
from collections import Counter
for c in ('ky','os'):
    a=more(c)
    mids={ftid(x['placeid']):k for k,x in a.items() if x['placeid'].startswith('ChIJ')and len(x['placeid'])==27}
    mids.update({x['placeid']:k for k,x in a.items()if x['placeid']})
    seen=set();hits=[];texts=[]
    patt=re.compile(r'barista[ -]?map|バリスタマップ|としがみ|toshigami|toshigami|歳時記年神|coffee shop yamamoto|コーヒーショップヤマモト|gokago|tasogare[ .]?coffee|Two Sam.s Up|Link Handmade|[リ]ヴォリ|Yakkosushi|ヤッコ寿司|奴寿司|吉野寿司|Genji (Osaka|restaurant)|熟成豚|熟豚|ken[ -]?don[ -]?ya|kamotomo|chikurintei',re.I)
    gids={r['localPageKey']:r['guide'] for r in csv.DictReader(open('books/'+c+'/work/guides.csv',encoding='utf-8-sig'))}
    for file in sorted(Path('books/'+c+'/downloads').glob('*.html.gz')):
        try:txt=U.unquote(gzip.open(file,'rt').read())
        except Exception:continue
        key=file.name.split('.')[0];name=gids.get(key,key)
        for mm in re.finditer(r'ChIJ[-a-zA-Z0-9_]{23}|0x[0-9a-f]{10,16}:0x[0-9a-f]{8,16}',txt):
            ref=mids.get(mm[0])
            if ref and (ref,name)not in seen:
                hits.append((ref,name,a[ref]['name'],mm[0]));seen.add((ref,name))
        words=set()
        for mm in patt.finditer(txt):
            if mm[0].casefold()in words:continue
            words.add(mm[0].casefold());texts.append((name,mm[0],re.sub('<[^>]+>','',txt[max(0,mm.start()-61):mm.end()+71]).strip().replace('\n',' ').replace('\t',' ')))
    save_tsv(c+'.mapmatches.tsv',hits)
    save_tsv(c+'.foodtexts.tsv',texts)
    print(c,len(hits),hits[:7],len(texts))
