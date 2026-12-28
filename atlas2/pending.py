from assist import *
from enrich import *
def pending(c,full=0):
 known=load(f'checks/baseline/{c}_final.json')
 pk={a['key']for a in known if a['pick']};rt={k for row in get_routes(c)for k in row['ids']}
 cut=0 if c=='sz'else known[299]['score']-(.012 if c in CN else .028)
 need=dir_needed(c); candidates_new=[x for x in need if get_score(x)>=cut]
 meanable=[x for x in candidates_new if not re.search(ruleal+'|'+rgxpoints,x['category'],re.I)]
 pat='|'.join('(?:'+p+')'for p in manual(c,'patterns')) if manual(c,'patterns')else '(?!)'
 alt=[x for x in meanable if not re.search(pat,x['name'],re.I)]
 p=Path('logs/'+c+'.possible')
 with p.open('w')as f:
  for i,x in enumerate(candidates_new,1):
   typ=x['category'].lower().replace(' restaurant','').replace(' japanese','')
   rank=next((n for n,a in enumerate(known,1)if get_score(x)>=a['score']),None)
   print(i,str(rank or '-'),'d'+str(x['id']),x['name'][:52],typ[:19],x['r'],x['v'],('*'if x not in alt else''),file=f)
 ext=sorted([a['score']for a in known[:300]]+[get_score(x)for x in alt],reverse=True)[299]
 current=[a for a in known[:300] if a['score']>=ext];dropped=[a for a in known[:300]if a not in current]
 print(c,len(need),'to verify',len(candidates_new),'possible beyond chain names',len(alt),'shift',300-len(current),'cut',round(ext,3),'dropped picks and stops',[a['name'][:21]for a in dropped if a['key'] in pk|rt])
 if full:
  for a in candidates_new[:full]:print(a['name'][:38],a['category'][:15],a['v'])
if __name__=='__main__':
 for c in sys.argv[1:] or list(CITIES):pending(c)

