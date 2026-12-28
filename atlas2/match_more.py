from finish import *
from rapidfuzz import process
def simple(s):
 n=unidecode(s or '').replace("'","").lower()
 n=re.sub(r'\b(shanghai|beijing|shenzhen|osaka|hong kong|taipei city|taipei|taiwan|kyoto|tokyo|japan|singapore|ward|dining|restaurant|bar|city|cafe|the|store|main store|co ltd|ltd|china|and|ramen|sushi|yakitori|branch|station)\b',' ',n)
 return re.sub('[^a-z0-9]','',n)
def alt_names(p,g):
 nom,native=g.get(p['key'],[None,'','',None])[1::2]
 opts=[nom,re.split(r' [·(]',nom)[0],p['name'],p['name'].split(' (')[0],p.get('native'),native]
 return set(k for k in map(simple,opts) if len(k)>3)
def find_more(c,trial=0):
 d=all_rows(c)
 group,exc,chains=decisions(c)
 rr=candidates(c,d);P=rr[:300]+[a for a in rr[300:] if a['key'] in manual(c,'extra')]
 notes=get_guide(c);seen=set();suggest=[]
 nm={a['key']:alt_names(a,notes) for a in d.values()}
 for a in P:
  ga=a['key'];na=alt_names(a,notes)
  for k in list(a['evidence']):na|=nm.get(k,set())
  pre={('g' if i[0] in 'wd' else i[0])for i in a['evidence']}
  for b in d.values():
   gb=b['key']
   if gb in a['evidence'] or b.get('closed') or b['v']<40:continue
   if gb[0] in pre or gb[0] in 'wd' and 'g'in pre:continue
   if not b.get('lat') and na.isdisjoint(nm[gb]):continue
   if b.get('lat') and (abs(a['lat']-b['lat'])>.01 or abs(a['lon']-b['lon'])>.013) and na.isdisjoint(nm[gb]):continue
   di=distance((a['lat'],a['lon']),(b['lat'],b['lon'])) if b['lat'] else 1e5
   if di>1000 and na.isdisjoint(nm[gb]):continue
   isref=any((d.get(k,{}).get('ta')==int(gb[1:])if gb[0]=='t'else b.get('ta')==int(k[1:]) if k[0]=='t' else False)for k in a['evidence'])
   pair=tuple(sorted((ga,gb)))
   if pair in seen:continue
   if not na or not nm[gb]:continue
   best=max((fuzz.ratio(s,t) for s in na for t in nm[gb]),default=0)
   if best<87 and not isref:
    if (di>250 or best<73) and (di>35 or best<62):continue
   if di>1000 and best<99 and not isref:continue
   seen.add(pair)
   k=group.get(gb,gb)
   action='*' if k!=gb or k in [q['key']for q in P] else ' '
   suggest.append((-(best+25*isref)+min(di/45,14),f"{ga} {gb} {int(di)} {int(best)}"+action+f" {notes.get(ga,[None,a['name']])[1][:28]} | {b['name'][:26]} {b['r']}/{b['v']}"))
 for _,s in sorted(suggest):print(s)
if __name__=='__main__':
 for c in sys.argv[1:]:find_more(c)

