from finish import *
for c in sys.argv[1:]:
 rr=candidates(c,all_rows(c));a=load('data/'+c+'_final.json')
 names={x['area']for x in a}
 pc=Counter()
 for j,x in enumerate(rr,1):
  if x['area'] not in names and pc[x['area']]<(9 if c=='hk' else 4):
   pc[x['area']]+=1
   print(c,x['area'],j,x['key'],x['r'],x['v'],x['name'][:40],(x.get('addr')or'')[:53])

