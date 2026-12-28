from study import *
def run(c):
 seeds=tsv(c+'.seeds.tsv')
 q=Q(c)
 screen=json.loads(Path('../../screen/'+c+'.json').read_text())
 orig={x['key']for x in screen}
 arr=json.loads(Path('../../candidate/'+c+'.out.json').read_text())
 out={x['key']:x for k,x,t in arr if t=='Closure flag'}
 d={}
 for l in Path(c+'.map').read_text().splitlines():
  if not l.strip() or l.startswith('#'):continue
  left,_,note=l.partition('|')
  ids,left=left.strip().split(' ',1)
  start,end=map(int,ids.split('-')) if '-'in ids else (int(ids),int(ids))
  for i in range(start,end+1):
   assert i not in d;i0=i-1
   g,name,alt=seeds[i0]
   key=left.strip()
   if key=='*':key=tsv(c+'.candidate.matches')[i0][2].split()[0].rstrip('*')
   if key!='-':
    keys=key.split()
    for k in keys:assert k in q.d or k in out,(i,k)
    if not note:
     if key in q.notes:note='Selected, direct match.'
     elif key in out:note='Closure signal for this location.'
     elif len(keys)==1:
      a=q.d[key]
      if g in a['allowed']:note='Qualifies numerically. Compare the distinct visit and alternatives.'
      else:note=f"Below the paired {g} threshold at {a['r']} from {a['v']:,} on the largest listing."
     else:raise Exception((i,keys))
   elif not note:note='No reliable matching place in the evidence pool.'
   d[i]=[i,key,note.strip()]
 missing=set(range(1,len(seeds)+1))-set(d);print('Missing',sorted(missing)[:20])
 write(c+'.challenge.tsv',[d[k]for k in sorted(d)])
 print('Entries',len(d),'unmatched',sum(1 for i,k,t in d.values()if k=='-'))
 print('Selected since screen',[(i,k)for i,k,t in d.values()if k in q.notes and k not in orig])
if __name__=='__main__':run(sys.argv[1])
