from siteedit import *
def add(c):
 a=Edition(c)
 records=rx('release_risk/'+c+'.add.json')
 a.append(records)
 for cc,k,t,nam,stars,n,url,why in rows('release_risk/joins.tsv')[1:]:
  if cc!=c:continue
  extra=next(o for o in records if o['key']==t)
  assert extra['joint']==k
  a.discovery([[a.d[k]['g'],nam,url,extra['date'],why,k+' '+t]])
 if c!='sg':return
 drop={'w212810':'A separate 4.2 from 64 reviews of the gallery at 62 Hill Street brings the combined rating to 4.493. The fire station exterior remains on the walk.',
       'w212829':'The former police station also appears as Hill Street Building. With its 3.8 from 72 reviews the combined score is 4.494. Look across the road to see its shutters on the Hill Street walk.',
       'd6306939':'The rating for Masjid Malabar is tempered by 3.6 from 51 reviews of the same mosque on Victoria Street. Its combined 4.458 falls short for a sight at this review count.'}
 for k,r in drop.items():
  a.drop(k,r)
  for f in ['start','access','why']:a.put(f,[k])
 save('staging/sg.part.tsv',[r for r in rows('staging/sg.part.tsv') if r[0] not in drop])
 a.legs2("""Old walls on Hill Street|Start with the National Museum and follow Armenian Street to the Peranakan Museum. Look for the Armenian Church at number 60 on Hill Street, then the red and white fire station and the rainbow shutters of the old police station. Finish across the street at Funan for a look at its indoor cycle path.|w19203 w19204 w536218""")
 a.permits('d16235303|Weekend tours|-|The distillery lists public tours at 3 pm on Saturdays and Sundays. A tour needs at least five guests in total. Confirm the session before travelling.')
 d='books/sg/match/decisions.tsv'
 save(d,[r for r in rows(d)if r[0]not in drop]+[[k,'Removed',v]for k,v in drop.items()])
if __name__=='__main__':
 for c in sys.argv[1:]:add(c)
