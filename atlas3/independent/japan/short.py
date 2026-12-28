from match import *
z=sys.argv[1]
d,seeds=load(z)
opts=json.load(open(z+'.matches.json'))
for j,((cat,en,ja),o) in enumerate(zip(seeds,opts),1):
 if len(sys.argv)>2 and cat not in sys.argv[2]:continue
 print(j,en[:23],*[f'{idx} {d[idx]["name"][:33]}' for i,(idx,v) in enumerate(o[:3]) if i==0 or v>max(.58,o[0][1]-.25)],sep='|')
