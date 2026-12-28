from enrich import *
BLACK=re.compile(r'agency|car service|package|accommodation|^hotel|tour operator|tour company|law firm|parking|real estate|lodging|hostel|travel service|hair salon|tutoring|health consultant|clinic|pet store|laundry|airport shuttle|airport transfer|language school',re.I)
def simscroll(c):
 rs=candidates(c,all_rows(c))
 seen=set()
 obs=[]
 for x in rs:
  if BLACK.search(' '.join(x['cat'][:1])):continue
  if x.get('ta'):seen.add('t'+str(x['ta']))
  obs.append(x)
 p=dir_needed(c);out=rated([x for x in obs if x['key'] not in seen]+[dict(x,key='d'+str(x['id'])) for x in p])
 print(c,len(rs),len(obs),len(p),len(out),[(j,round(get_score(out[j-1]),3),sum(o['key'].startswith('d') for o in out[:j])) for j in [250,300,350,400,450,500] if len(out)>=j])
if __name__=='__main__':
 for c in sys.argv[1:]:simscroll(c)
