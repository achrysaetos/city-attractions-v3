from audit import *
def summary(c,a=1,b=999):
 data,out,dis,se=get(c)
 rows=tsv(home/f'{c}.matches0.tsv')
 for n,r in enumerate(rows[a-1:b],start=a):
  k=se[n-1][0]
  alts=[]
  for x in r[2:5]:
   i=int(x.split('=')[0])
   d=data[i]
   name=d['native'] or d['name']
   score=int(x.split('=')[1].split(' ')[0])
   if alts and score<30:continue
   if alts and ('*' in alts[0])and score<66:continue
   if len(alts)>1 and (score<47):continue
   alts.append(str(i)+':'+(name[:16] if name!=r[1] else '=')+(' *' if d['lat'] and k in d['allowed'] else ' ')+str(d['r'])+'/'+str(d['v'])+((' %.2f'%d['q']) if len(d['obs'])>1 else ''))
  print(n,r[1],*alts)
if __name__=='__main__':summary(sys.argv[1],*(int(x) for x in sys.argv[2:]))
