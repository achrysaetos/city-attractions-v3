from rv import *
cat=sys.argv[2]
items=pathlib.Path(z+'.'+cat+'.other.tsv').read_text().splitlines()
whys={k:reason for r in rows('blind/'+z+'/team/'+z+'.reject.tsv')+rows('staging/'+z+'.reject.tsv') for keys,reason in [r[:2]] for k in keys.split()}
for i in map(int,sys.argv[3:]):
 k=items[i].split('\t')[1]; x=d[k];print(i,brief(x),x['web'][:69],whys.get(k,'')[:190])
