import io,base64,html,json,csv,zipfile,collections,urllib.parse
from pathlib import Path
dest=Path('../outputs/city-atlas-261226')
with zipfile.ZipFile(dest/'City-Atlas.zip')as z:
 def t(n):return list(csv.DictReader(io.StringIO(z.read(n+'.csv').decode('utf-8-sig'))))
 full=t('All ranked places')+t('Additional places')
 pool=t("Evidence/Candidate scores")
 pairs=t('Evidence/Source pairs')
ids={x['Atlas ID']:x for x in full}
src=collections.defaultdict(list)
for x in pairs:
 src[x['Atlas ID']].append(dict(r=float(x['Stars']),n=int(x['Reviews']),u=x['Place or reference page'],src=x['Platform and provider'],count=('≈' if x['Rounded count']=='Yes' else '')+x['Displayed count'],nm=x['Listing name']))
out=[];flags=[]
for x in pool:
 k=x['Candidate ID'];r=float(x['Stars']);n=int(x['Reviews']);pos=int(x['Position at 0.20'])
 if pos>300 and r>=4.8 and n>=1000:
  orig=ids.get(k,{})
  out.append(dict(id=k,name=orig.get('Name')or x['Source title'],city=x['Destination'],pos=pos,tag=orig.get('Area',''),s=[dict(r=r,n=n,u=x['Source link'],src=x['Rating source'],count=('≈'if x['Rounded count']=='Yes'else'')+x['Displayed count'],nm=x['Source title'])],status='Additional pick' if orig else 'Research only'))
 if pos<=300 and any(o['r']<4.3 for o in src[k][1:]):
  flag=any(o['r']<4.3 and o['n']>n for o in src[k][1:])
  orig=ids[k];assert flag==(orig['Larger listing below 4.3']=='Yes')
  flags.append(dict(id=k,name=orig['Name'],city=x['Destination'],pos=pos,tag=orig['Category']+' · '+orig['Area'],s=src[k],status='More reviews below 4.3' if flag else 'Lower rating elsewhere',larger=flag))
test=json.loads(Path('checks/missed.json').read_text())
assert len(out)==183 and len(flags)==405 and sum(p['larger']for p in flags)==36 and len(test)==25
assert len(set(p['id']for p in out+flags+test))==613
for p in out+flags+test:
 for s in p['s']:
  assert urllib.parse.urlsplit(s['u']).scheme=='https'
d=dict(outside=out,conflicts=flags,examples=test)
tpl=Path('check_report.html').read_text()
tpl=tpl.replace('__LOGO__',next(l for l in Path('app/base.html').read_text().splitlines() if 'class="brand"'in l))
for g in ['dmsans','newsreader']:
 tpl=tpl.replace('__'+g+'__',base64.b64encode(Path('fonts/'+g+'.ttf').read_bytes()).decode()).replace('__'+g+'info__',html.escape(Path('fonts/'+g+'.txt').read_text()))
tpl=tpl.replace('__DATA__',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e'))
(dest/'Ranking-audit.html').write_text(tpl)
print({k:len(v) for k,v in d.items()},'rows',len(tpl.encode()))

