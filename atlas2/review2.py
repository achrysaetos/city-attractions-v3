"""Make an offline decision explorer from the same frozen records as the travel files."""
import json,html,base64,re,sys,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from urllib.parse import urlsplit
from web import inline,encodefile
from local_context import extra as other_rating
from v2 import CITIES,SOURCES,load
OUT=Path('../outputs/city-atlas-revised/Ranking-audit.html')
maps={'Included':'Y','Below evidence test':'N','Failed visitor test':'V','Capacity limit':'C'}
src={v:k for k,v in SOURCES.items()}
def parse_cases():
 allc=defaultdict(list)
 for j,line in enumerate(Path('audit/cases.txt').read_text().splitlines()):
  if not line.strip():continue
  ids,title,note,*extra=map(str.strip,line.split('|'))
  code,k,st=ids.split()
  assert code in CITIES and st in 'YNVXC' and len(extra)in(0,2,4)and note.endswith('.'),line
  if extra:assert all(urlsplit(v).scheme=='https'for v in extra[::2])
  allc[code].append([k,st,title,note,*extra])
 return allc
def generate(name):
 labels=parse_cases();total=0
 challenge=load('release/challenge.json')
 blocks=[];meta={};wanted='city region local pool total size single multi stable areas eligible second strict verified visitorLoss capLoss vary b refsize median firstDate lastDate near seen prior new carried tinyFlip tickDown tickUp certain loss removed oldUnknown impact withOpinion'.split()
 count=Counter()
 for c in CITIES:
  r=load('release/'+c+'.dossier.json')
  p=r['places'];m=r['meta'];s={x['key']:x for x in load('release/'+c+'_final.json')}
  meta[c]={k:m[k]for k in wanted}
  meta[c]['samples']=labels[c]
  meta[c]['tabelog']={k:info for k in s if (info:=other_rating(c,k))}
  meta[c]['overlap']=m['prior']-m['carried']
  meta[c]['leads']={t:sum(1 for q in p if q['rank']and (q['primary'][0]in('wd'if t=='g'else t)))for t in 'gctj'}
  assert m['pool']==len(p)and m['size']==len(s)
  entries=[];found={}
  def pair(o):
   name=o['src'];kind=src[name]
   assert o['url'].startswith('https://'),o['url']
   return [o['key'],kind,o['r'],o['n'],o['shown']if o['round']else'',o['date'],o['origin'],o['url'],o['updated'],o['page']if kind=='u'else'']
  for q in p:
   k=q['k'];state=maps[q['s']]
   assert bool(q['rank'])==(k in s)
   obs=[pair(o) for o in q['obs']]
   entries.append([k,q['n'],q['l'],q['area'],state,q['reason'],q['rank'],q['old'],q['oldname'],obs,q['tick'],q['t'],q['c'],q['cf'],q['sf'],q['numeric'],q['cat'],s.get(k,{}).get('site',''),s.get(k,{}).get('reason','')])
   found[k]=state
  omitted=r['excluded']+r['old']
  for a in omitted:
   o=[a['k'],a['k'][0],a['r'],a['v'],a['shown']if a['rounded']else'',a['date'],a['n'],a['url'],'','']
   alias='raw_'+a['k'] if a['k'] in found else a['k']
   entries.append([alias,a['n'],a['name'],a['area'],'X',a['reason'],0,a['old'],'',[o],[],0,0,0,0,False,a['s'],a['cluster'],''])
   assert alias not in found,(c,alias,'dupe')
   found[alias]='X'
  assert len(found)==len(entries)
  assert sum(m['removed'].values())+m['oldUnknown']==len(omitted)
  for k,st,title,*_ in labels[c]:
   assert k in found and found[k]==st,(c,k,title,st,found.get(k))
  meta[c]['checks']=[]
  for item in challenge['cities'][c]['items']:
   ids=[q['id'] for q in item['matches']]
   assert all(k in found for k in ids)
   meta[c]['checks'].append([item['num'],item['prompt'],item['status'],item['note'],ids])
  entries.sort(key=lambda o:(o[1].casefold(),o[0]))
  script=inline(entries)
  blocks.append('<script id="raw-'+c+'" type="application/json">'+script+'</script>')
  total+=len(entries)
  count.update([a[4]for a in entries])
  print(c,len(entries),m['eligible'],m['size'],len(labels[c]),flush=True)
 doc=Path('audit/page.html').read_text()
 styles=Path('app/style.css').read_text().split('*{box-sizing:border-box}',1)[0]+'\n'+Path('audit/layout.css').read_text()
 for key in ('newsreader','dmsans'):
  styles=styles.replace('__'+key.upper()+'__',encodefile('fonts/'+key+'.ttf'))
  doc=doc.replace('__'+key.upper()+'_LICENSE__',html.escape(Path('fonts/'+key+'.txt').read_text()))
 bundle=inline(dict(m=meta,sources=SOURCES,scope=total,legend=challenge['legend']))
 doc=doc.replace('__STYLES__',styles).replace('__MODEL__',bundle).replace('__ROWS__','\n'.join(blocks)).replace('__APPLICATION__',Path('audit/go.js').read_text().replace('__CHECKS__',Path('audit/challenge.js').read_text()))
 assert not re.search(r'__(?:STYLES|MODEL|ROWS|APPLICATION|DM[S]ANS|NEWSREADER)__',doc)
 Path(name).write_text(doc)
 print('audit',name,Path(name).stat().st_size,total,count,flush=True)
if __name__=='__main__':generate(sys.argv[1] if len(sys.argv)>1 else OUT)
