from pool import *
def other(c,gs='AR',incl=1,sort='v',rx='',skip=0,n=140):
 data,d=load(c)
 seen={k for line in Path(c+'.preliminary.tsv').read_text().splitlines()for k in line.split('\t')[3].split()}
 rank=lambda a:a[sort]
 seen2=[a for a in sorted(data,key=rank,reverse=True)if a['key']not in seen and a['g']in gs and (a['g']in a['allowed'] if incl==1 else bool(a['allowed'])and a['g']not in a['allowed']if incl==2 else True)and re.search(rx,' '.join([a['name'],*a['alt']]),re.I)]
 print(len(seen2))
 for a in seen2[skip:skip+n]:print(a['key'],a['g'],a['name'][:36],a['r'],a['v'],a['allowed']if incl!=1 else'')
if __name__=='__main__':exec(sys.argv[1])
