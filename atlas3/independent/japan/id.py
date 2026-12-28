from match import *
city,*queries=sys.argv[1:]
d,seeds=load(city)
for j,x in enumerate(d):
    if str(j) in queries or x['key'] in queries or any(re.search(q,'|'.join([*x['alt'],x['name'],x['native']]),re.I) for q in queries if not q.isdigit() and not re.match('^[a-z]\\d+$',q)):
        print(j,x['key'],','.join(dict.fromkeys([x['name'],*x['alt']])),x['area'],x['addr'][:150])
