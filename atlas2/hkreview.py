from v2 import *
from pathlib import Path
import sys
ROOT=Path('agents/hksg')
def close_ct(c):
 d=get_sources(c);g,exc,ch=decisions(c)
 names=get_guide(c)
 def join(x):return g.get(x['key'],x['key'])
 opts=[a for a in d.values()if a['key'][0]in'wtd' and a.get('lat')and not a.get('closed') and (a['off']or 0)<500]
 rows=[]
 for x in sorted(d.values(),key=lambda a:-a['v']):
  k=x['key'];root=join(x)
  if k[0]!='c' or not x['lat'] or x.get('closed') or root in exc or root!=k or any(join(a)==root for a in opts)or x['v']<40:continue
  match=[]
  for y in opts:
   a,b=cmp(x,y);kid=join(y)
   if a>550 and b<84:continue
   sn=names[kid][1][:27]if kid in names else y['name'][:27]
   match.append((a*.12-b,a,b,kid,sn,y.get('addr')or''))
  u={};s0=[]
  for _,a,b,kid,sn,addr in sorted(match):
   if kid in u:continue
   u[kid]=True
   s0.append(f'{kid} {sn} {round(a)}m')
   if len(s0)>=6:break
  rows.append(f"{k} {x.get('ctname') or x['name']} {x['r']}/{x['v']} {x['name'][:30]} {x.get('addr','')[:40]}|"+'/'.join(s0))
 Path('checks/'+c+'.ctcomp').write_text('\n'.join(rows)+'\n')
 print(c,'CT candidates',len(rows))
def snapshot(c,tag):
 q=load(f'checks/{c}.main.json');why=visitor(c);drop=dropped(c);sel=[x for x in q if x['key']not in why and x['key']not in drop]
 path=ROOT/(c+tag+'.json')
 assert not path.exists()
 dump(path,sel)
 print(c,tag,len(sel))
def rangeget(a,n):
 for i in a.split(','):
  if '-'in i:
   x,y=i.split('-')
   yield from range(int(x or 1),int(y or n)+1)
  else:yield int(i)
def show(c,t,a='-',flags='d'):
 rows=load(ROOT/(c+t+'.json'));guide=get_guide(c)
 for i in rangeget(a,len(rows)):
  if i>len(rows):continue
  x=rows[i-1];k=x['key'];g=guide.get(k)
  title=g[0]+' '+g[1]if g else '* '+x['name'][:50]
  spec='!'if x['second']else '-' if x['anylow']else'+'if x['verified']else''
  parts=[f"{i} {spec}{title}"]
  if 'k'in flags:parts.append(k)
  if 'a'in flags:parts.append(x['area'])
  if 'd'in flags:parts.append(','.join(f"{p['type']}{p['rating']}/{p['reviews']}"for p in x['pairs']))
  if 'u'in flags or 'm'in flags and not g:parts.append((x.get('addr')or'')[:97])
  if 'm'in flags and not g or 'c'in flags:parts.append(str(x.get('cat') or '')[:65])
  if 'n'in flags:parts.append(g[2] if g else '-----')
  if 'w'in flags:parts.append(x.get('website')or'')
  if 'h'in flags:parts.append(str([p['listing']for p in x['pairs']])[:140])
  print('|'.join(parts))
def apply(c,t):
 rows=load(ROOT/(c+t+'.json'));guide=get_guide(c)
 reasons={
 'r':'The venue is well reviewed, but comparable food or drink is easy to find nearby.',
 'b':'A branch or dining concept with close substitutes in other cities.',
 'h':'Service, buffet or hotel setting drives the appeal. A separate trip is hard to justify.',
 's':'A practical shopping stop with similar offerings at other malls or retail branches.',
 't':'The venue depends on a special event, membership, lessons or a booking for an incidental service.',
 'g':'Green space or local facilities with similar, more distinctive options on this list.',
 'l':'The broader site already covers this stop without a second visit.',
 'x':'The listing covers several different activities or lacks a clear, stable visitor entrance.',
 'c':'The activity is common across destinations, with little evidence of a distinctive local experience.',
 'e':'The lower comparison and similar alternatives weaken the case for a dedicated trip.',
 'p':'Access depends on a private facility or a specific programme, and public entry is uncertain.',
 }
 seen=set();why=visitor(c);drop=dropped(c);new=defaultdict(list)
 for line in sys.stdin.read().splitlines():
  if not line.strip()or line.startswith('#'):continue
  q,typ,body=(line.split(' ',2)+[''])[:3]
  if typ=='v':
   i=int(q);k=rows[i-1]['key']
   vals=body.split('|')
   assert 3<=len(vals)<=4,(i,k,line)
   old=guide.get(k)
   if old:
    vals=[old[j] if v=='~' else v for j,v in enumerate(vals)]
    if len(vals)==3 and old[3]:vals.append(old[3])
   assert vals[0]in CATEGORIES and '~'not in vals
   guide[k]=tuple((vals+[None])[:4]);continue
  ids=[rows[i-1]['key']for i in rangeget(q,len(rows))]
  assert not set(ids)&seen,(q,ids,set(ids)&seen)
  seen.update(ids)
  if typ in TESTS:
   assert len(ids)==1 and len(body)>19 and '|'not in body
   why[ids[0]]=(typ,body);drop.pop(ids[0],None)
  else:
   for k in ids:
    drop[k]=body or reasons[typ];why.pop(k,None)
 for k,text in drop.items():new[text].append(k)
 Path('edits/'+c+'.why').write_text('\n'.join('|'.join([k,*v])for k,v in why.items())+'\n')
 Path('edits/'+c+'.drop').write_text('\n'.join(' '.join(v)+'|'+text for text,v in new.items())+'\n')
 Path('edits/'+c+'.guide').write_text('\n'.join('|'.join([k,*[w for w in vals if w is not None]])for k,vals in guide.items())+'\n')
 print(c,'retained',len(why),'dropped',len(drop),'missing guide',len(why.keys()-guide.keys()),'outstanding',len({x['key']for x in rows}-why.keys()-drop.keys()))
if __name__=='__main__':
 cmd=sys.argv[1];a=sys.argv[2:]
 if cmd=='ct':
  for c in a:close_ct(c)
 elif cmd=='new':snapshot(*a)
 elif cmd=='view':show(*a)
 elif cmd=='use':apply(*a)
