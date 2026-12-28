"""One-shot preparation of the public, pre-comparison guide record."""
from inspect_sources import *
import shutil
def sha(p):return hashlib.sha256((home/p).read_bytes()).hexdigest()
def counts(seq):return dict(Counter(seq).most_common())
def article_meta(g):
 v=g['publisher'];n=int(g['guide'][1:]); s=string(article(n))[:1200]
 if not g['byline']:
  if v=='Nomfluence'and ' By Rachel Gouk •'in s:g['byline']='Rachel Gouk'
  if v=='SmartShanghai':
   m=re.search(r'\bBY\s+([^|]{2,51}?)\s*\|',s)
   if m:g['byline']=m[1]
   elif ' BY SMARTSHANGHAI ' in s:g['byline']='SmartShanghai'
   elif ' BY JULI DENO ' in s:g['byline']='Juli Deno'
 g['family']={'Vogue Taiwan':'Condé Nast','Condé Nast Traveller':'Condé Nast','Historic Shanghai':'Historic Shanghai / Shanghai Art Deco','Shanghai Art Deco':'Historic Shanghai / Shanghai Art Deco','解放日报 via 人民网上海':'解放日报','Songjiang District':'Shanghai district offices','Jing’an District':'Shanghai district offices'}.get(v,v)
 if n in {753,830,836}:g['family']={753:'解放日报',830:'文汇报',836:'中国文化报'}[n]
 g['role']={'Tour operator guide':'Operator','Travel marketplace editorial':'Marketplace','District authority':'Government','Local editorial':'Local reporting','Heritage specialist':'Specialist','Food specialist':'Specialist','Specialist guide':'Specialist'}.get(g['kind'],'Travel editorial')
 g['ageBasis']='First publication' if g['published']else 'Update only'if g['modified']else'Undated'
 g['ageClass']='Undated' if g['ageBasis']=='Undated' else ('Before 2020'if(g['published']or g['modified'])[:4]<'2020'else '2020–23'if(g['published']or g['modified'])[:4]<'2024'else '2024–26')
 g['localPageKey']=key(g['url'])
 return g
def prepare():
 run()
 gs=[article_meta(g)for g in sorted(GUIDES.values(),key=lambda g:int(g['guide'][1:]))]
 ms=sorted(LEADS,key=lambda v:v['mention'])
 cs=[dict(guide='G'+n.zfill(3),topic=s,name=k,flag=t,reason=y)for n,s,k,t,y in rows('cautions.tsv')]
 assert all(x['guide']in {g['guide']for g in gs}for x in cs),[x['name']for x in cs if x['guide']not in {g['guide']for g in gs}]
 urls=[url for g in gs for url in [g['url']]+g['otherPages'].split()]
 assert len(set(urls))==len(urls),Counter(urls).most_common(5)
 assert not set(urls)-{z[3]for z in idx().values()}
 assert len({m['mention']for m in ms})==len(ms)
 assert sha('ledger/baseline-v3.json')==rows('ledger/baseline.sha256')[0][0].split()[0]
 for line in (home/'ledger/initial.sha256').read_text().splitlines():
  h,p=line.split();assert sha(p)==h
 d=[g for g in gs if g['layer']=='Guide'];dm=[m for m in ms if m['layer']=='Guide']
 stat=dict(started=(home/'ledger/started.txt').read_text().strip(),sealed=now(),baseline=sha('ledger/baseline-v3.json'),policy=sha('PLAN.md'),attempts=len(history()),usablePublicPages=len(idx()),articles=len(d),mentions=len(dm),publisherLabels=len({g['publisher']for g in d}),families=len({g['family']for g in d}),roles=counts(g['role']for g in d),language=counts(g['language']for g in d),topic=counts(m['topic']for m in dm),vintage=counts(g['ageClass']for g in d),ageEvidence=counts(g['ageBasis']for g in d),otherSources=len(gs)-len(d),otherMentions=len(ms)-len(dm),flags=len(cs),pagesUsed=len(urls))
 print(json.dumps(stat,ensure_ascii=False,indent=2))
 if '--seal' not in sys.argv:return
 f=home/'ledger/frozen';f.mkdir()
 shutil.copyfile(home/'PLAN.md',f/'protocol.md')
 for name,items in [('articles',gs),('mentions',ms),('cautions',cs)]:
  tocsv(f/(name+'.csv'),items)
 (f/'manifest.json').write_text(json.dumps(stat,ensure_ascii=False,indent=2)+'\n')
 (f/'bundle.sha256').write_text(''.join(sha(p)+'  '+p.name+'\n'for p in sorted(f.glob('*'))))
 print('Register checksum',sha(f/'bundle.sha256'))
if __name__=='__main__':prepare()
