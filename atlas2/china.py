from ctmore import *
f=Fetch(1.9)
for city in ['sz','bj']:
 url=CTPATH+'sight/'+CT[city]+'.html'
 f.page(f'raw/ct/{city}/s001.json',url,ct_list,'ct'+city)
 dump(f'raw/ct/{city}/links.json',dict(rows=extras(tree('ct'+city))))
 ct_collect(city,'s',30,fetch=f)
 ct_collect(city,'r',90,fetch=f)
for city in ['sz','bj']:
 s=[x for x in ct_base(city,'s') if x['commentCount']>=50]
 ct_fetch_detail(city,sorted(s,key=rawscore,reverse=True),f)
 r=[x for x in ct_base(city,'r') if x['commentCount']>=60 and x['commentScore']>=4.3]
 ct_fetch_detail(city,sorted(r,key=rawscore,reverse=True)[:225],f)
