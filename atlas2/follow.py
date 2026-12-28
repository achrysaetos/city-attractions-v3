from finish import *
def remain(c,pat):
 d=all_rows(c)
 rr=candidates(c,d)
 ks={x['key']for x in load('data/'+c+'_final.json')}
 for i,a in enumerate(rr,1):
  k=a['key']
  if k in ks or not re.search(pat,'|'.join([k,a['name'],a.get('native') or '']),re.I):continue
  linked=[(int(cmp(d[q],a)[0]),q,d[q]['name'][:11])for q in ks if q in d and d[q].get('lat') and cmp(d[q],a)[0]<145]
  if a.get('ta')and 't'+str(a['ta'])in d:
   v=d['t'+str(a['ta'])]
   if v['key']not in a['evidence']:linked.append(('TA:'+str(int(cmp(a,v)[0])),v['key'],v['name'][:18]))
  print(i,k,a['name'][:38],str(a.get('native')or'')[:15],a['r'],a['v'],a['area'],(a.get('addr')or'')[:42],*linked[:4])
if __name__=='__main__':remain(*sys.argv[1:])
