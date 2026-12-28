from v2 import *
def byline(c,sequence,extra):
 lines=Path('checks/'+c+'.dcmp').read_text().splitlines()
 chosen=set()
 for pair in sequence.split():
  first,last=map(int,(pair.split('-')[0],pair.split('-')[-1]));chosen.update(range(first,last+1))
 joins=list(extra)
 for i,l in enumerate(lines,1):
  if i not in chosen:continue
  a,b=l.split('|')[0].split()[-2:]
  joins.append([a,b])
 g,ex,ch=decisions(c);why=visitor(c);drop=dropped(c);guide=get_guide(c);d=get_sources(c);pool={x['key']:x for x in choose(c,d)}
 old={g.get(z['key'],z['key']) for z in load(f'data/{c}_final.json')if z['rank']}
 store={};seen=set()
 for a,b in joins:
  if a==b:continue
  assert g.get(a,a)==a and g.get(b,b)==b,(a,b)
  members={a,b}
  for t in list(members):
   members.update(store.get(t,set()))
  for t in members:store[t]=members
 def quality(k):
  return (k in why,k in drop,k in old,k in guide,k[0]=='w',k[0]=='d',pool.get(k,{}).get('v',0),k)
 li=[]
 for k,group in store.items():
  if k in seen:continue
  seen.update(group)
  items=sorted(group,key=quality,reverse=True)
  assert all(t in pool and t not in ex for t in items),(c,items)
  assert all(t not in why for t in items),items
  if any(t in ch for t in items):print('chain',items)
  li.append(' '.join(items))
 print(c,len(joins),len(li))
 if 'go'in sys.argv:
  with open('edits/'+c+'.merge','a')as f:f.write('\n'+'\n'.join(li)+'\n')
byline('hk','1-5 21-73 75-87 89 91-95 97-99 101-103 106 108-111 113 115 117 120 128-131',[['w385470','t593159'],['w1722687','w1861920'],['d14655001','t4161889']])
byline('sg','1-7 47-74 76-84 86-95 97 102 111-117',[])

