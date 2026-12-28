from match import *
for city in sys.argv[1:]:
 d,seeds=load(city)
 opts=json.load(open(city+'.matches.json'))
 overrides={}
 for line in pathlib.Path(city+'.map').read_text().splitlines():
    if not line.strip() or line.startswith('#'): continue
    i,idx,*note=line.split(' ',2)
    assert int(i) not in overrides,i
    overrides[int(i)]=[[] if idx=='-' else list(map(int,idx.split(','))),*note]
 with open(city+'.challenge.tsv','w') as f,open(city+'.review','w') as g:
  for i,((cat,en,ja),choices) in enumerate(zip(seeds,opts),1):
    vals,*note=overrides.get(i,[[choices[0][0]]])
    print(i,' '.join(d[v]['key'] for v in vals) or '-',note[0] if note else '-' if vals else 'No unambiguous record found',sep='\t',file=f)
    if vals and i not in overrides: print(i,en[:24],d[vals[0]]['name'][:40],file=g)
