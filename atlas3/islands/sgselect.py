from food import *
from public import *
from intelligence import docmap
def selected_sg():
 obs=load('sg');seeds={k for i,keys,note in rows('sg.challenge.tsv')for k in keys.split()};docs=docmap('sg')
 denied=set(urlsplit(m['url']).netloc for path in pathlib.Path('cache').rglob('*.json') for m in [json.load(open(path))] if m.get('code') in (401,403,429))
 sg=[x for x in obs if x['state']=='Review' and x['g']=='F' and x['key']in docs]
 keeppat='[Ss]ingaporean|[Pp]eranakan|[Hh]awker|[Tt]eochew|[Kk]aya|[Ss]atay|[Cc]rab|[Ll]aksa|Bak Kut|[Nn]yonya|[Hh]alal|[Mm]alay|[Cc]antonese|[Kk]opi|[Rr]oti|[Tt]ea [Hh]ouse|[Ss]eafood|[Mm]alay|[Mm]ichelin|[Cc]ocktail|[Ff]ood court|[Dd]im [Ss]um|[Bb]arbecue pork|[Hh]ainanese|[Nn]oodle|[Vv]egetarian|[Hh]okkien|[Cc]hicken rice'
 mm=match('sg',sg,40);sets=[[],[],[],[]];seen=set()
 for x in sg:
  k=x['key'];u=docs[k];dom=urlsplit(u).netloc
  if dom in denied or u in seen or not u.startswith('https://') or fetch(u)[0].get('code'):continue
  if re.search('[?]|booking|[.]app/|whatsapp|download|facebook|api[.]|pay[.]|shop[.]|[.]be/|[.]bio/|[.]ly/|tiktok|[.]me/|[.]io/|ctrip|wanderlog|tripadvisor|google|[.]link/|sitelift|order|checkout|payment|reserve/|reservations|delivery|bistrochat|foodpanda|grab[.]|opentable|linktr[.]|chope[.]',u,re.I):continue
  group=0 if k in seeds else 1 if re.search(keeppat,' '.join(x['alt']+x['tags'])) else 2 if k in mm else 3
  sets[group].append(u);seen.add(u)
 for j,vs in enumerate(sets):
  print(j,len(vs));open('sg.sel'+str(j)+'.urls','w').write('\n'.join(vs)+'\n')
if __name__=='__main__':selected_sg()
