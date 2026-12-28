from readalong import *
ids_used={r['guide'][1:].lstrip('0')for r in csv.DictReader(open('work/guides.csv',encoding='utf-8-sig'))if r['layer']=='Guide'}
def words(t,lenmatch=35):
 s=norm(t)
 return set(s[j:j+lenmatch]for j in range(len(s)-lenmatch))
def check():
 sets={}
 for j in idlist('','UR'):
  try:t=utr(j)
  except:continue
  if t:sets[j]=words(t)
 union=set()
 for i in ids_used:
  if i in sets:union |= sets[i]
 for n,t in sets.items():
  z={k:len(t&sets[k]) for k in sets if k!=n and k in ids_used}
  if n in ids_used:
   z={k:v for k,v in z.items() if v>60}
   base={u for k in z for u in sets[k]}
  else:base=union
  top=sorted(z,key=z.get,reverse=True)[:4]
  pct=round(len(t & base)*100/len(t))
  if (pct>3 or (n not in ids_used and int(n)>375)):print(n,pct,[(j,z[j])for j in top if z[j]>30])
if __name__=='__main__':check()
