"""Wholly manual acceptance of seed -> candidate matches. Machine suggestions are not judgments."""
from review import *
def querydata(c):
 pool=candidates(c)
 out={o['key']:o for k,o,h in candidates(c,'outpool') if h in ['Closure flag','Outside']}
 labels={**out,**pool}
 cols=codes(c); back={k:n for n,k in cols.items()}
 seeds={str(n):a for n,a in enumerate(rows(c+'.seeds.tsv'),1)}
 path=D/(c+'.proposals')
 if not path.exists():
  matches=json.loads(Path(c+'.matches.json').read_text())
  dump(path,{i:matches.get(i,[]) for i in seeds})
 known=json.loads(path.read_text())
 return labels,seeds,known,cols,back
def readbook(c):
 labels,seeds,choices,cols,back=querydata(c);ans={}
 p=D/(c+'.check')
 if not p.exists():return ans
 for l in p.read_text().splitlines():
  if not l.strip() or l.startswith('#'):continue
  ids,sep,note=l.partition('|')
  note=note.strip() or '-'
  assert not re.search('[;:]',(note)),l
  for one in ids.split():
   idx,b,target=one.partition('=')
   if not b:
    assert choices[idx],idx
    target=choices[idx][0][0]
   assert idx not in ans,(idx,ans.get(idx),l)
   assert idx in seeds
   ks=[cols.get(x,x)for x in target.split(',')]
   for k in ks:assert k=='-'or k in labels,(idx,k,l)
   if ks==['-'] and note=='-':reason='No matching venue with usable review evidence was identified.'
   else:reason=note
   ans[idx]=(idx,' '.join(ks),reason)
 return ans
def display(c,start=1,end=2000,threshold=.55,depth=2):
 labels,seeds,choices,cols,back=querydata(c)
 ans=readbook(c)
 lines=[]
 for idx,(g,n,alias) in seeds.items():
  if int(idx)<start or int(idx)>end or idx in ans:continue
  chunks=[idx+g+' '+n]
  for j,(k,s) in enumerate(choices[idx][:depth]):
   if s<threshold and j>0:continue
   r=labels.get(k)
   if not r:continue
   mark='*'if r.get('state')=='Review'else '!'if not r.get('state')else ''
   extra=''if s>=1.05 and flat(r['name']) in [flat(n),flat(alias)]else ' '+r['name'][:34]
   if s<.42:continue
   chunks.append(mark+back.get(k,k)+extra)
  lines.append(' > '.join(chunks))
 print('\n'.join(lines))
def complete(c):
 labels,seeds,choices,cols,back=querydata(c);ans=readbook(c)
 print(c,len(ans),'of',len(seeds),'manual',sum(y!='-'for x,y,z in ans.values()),'linked')
 if len(ans)!=len(seeds):
  print('remaining',' '.join([i for i in seeds if i not in ans][:60]));return False
 tab(c+'.challenge.tsv',[ans[i]for i in seeds]);return True
if __name__=='__main__':
 args=sys.argv[1:]
 if args[0]=='write':
  for c in args[1:]:complete(c)
 else:
  c,*opts=args;display(c,*(conv(v)for conv,v in zip([int,int,float,int],opts)))
