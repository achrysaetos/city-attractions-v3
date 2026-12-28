from siteedit import *
def ingest(c):
 a=Edition(c)
 base='release_risk/'+c+'.'
 for j in rows(base+'last.join.tsv'):
  assert all(k in a.d for k in j)
  a.unique('join',[j])
 for ext in ['last','guide']:
  path=ROOT/(base+ext+'.json')
  if path.exists():
   # The weaving studio and glass shop have general reviews. Keep ticket evidence specific.
   a.append([x for x in rx(path)if x['joint']not in ('kl86721','kl47399')])
 extra=rows(base+'last.discovery.tsv')
 for x in extra:
  if x[-1].split()[0]in ('kl86721','kl47399'):
   x[-1]=x[-1].split()[0]
   x[-2]+=' General venue figures are kept separate from the specific workshop rating.'
 a.discovery(extra)
 if c=='sg':
  a.put('reject',['w441548','The two names refer to 48 Peck Seah Street. The weekday set lunch offers a good comparison of fish and lamb kebabs. For a dedicated trip, Alaturka’s house-made yoghurt and Shabestan’s wider Persian grill offer stronger reasons to go.'])
  a.discovery([['F','Fat Prince','https://www.fatprincesg.com/','2026-12-28','The operator lists Fat Prince at 48 Peck Seah Street, including lunch on weekdays.','w441548'],['F','Royal Lunch','https://www.fatprincesg.com/_files/ugd/2aaf1d_1cc3b3607338496fa8c8b4dd7d97edf1.pdf','2026-12-28','The lunch menu offers a dip, mezze and two kebabs, including crispy red snapper and braised lamb.','w441548']])
 if c=='ty':
  k='w126940'
  reason='The Tripadvisor listing for Namiyoke Inari-jinja has 3.8 from 198 reviews. Its addition brings the combined score to 4.114. The shrine remains a waypoint at the edge of the outer market.'
  a.drop(k,reason)
  for kind in ['access','start','why']:
   if (ROOT/f'staging/ty.{kind}.tsv').is_file():a.put(kind,[k])
  a.legs2("""Over the Sumida for monja|Walk through Tsukiji Outer Market to Namiyoke Shrine, then cross Kachidoki Bridge for the river view. Turn towards Nishinaka Bridge for Monja Street. Compare the menus on the way towards Tsukishima Station, then double back for Moheji Honten at 3-16-9.|w480326 w126916 w4999875
Beyond the tuna counter|Look closely at the stonework of Tsukiji Hongwanji. Cross into the outer market for a bluefin bowl at Seagen and continue past the kitchen stalls. Walk to the southeast edge to see the food memorials at Namiyoke Shrine.|d5373550 w480326 w2335290""")
  d='books/ty/match/decisions.tsv'
  save(d,[r for r in rows(d) if r[0]!=k]+[[k,'Removed',reason]])
if __name__=='__main__':
 for c in sys.argv[1:]:ingest(c)
