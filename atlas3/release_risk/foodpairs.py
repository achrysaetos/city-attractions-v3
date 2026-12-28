"""Supplement independent direct restaurant observations whose names and locations identify the same dining room."""
from checkct import *
table="""sg c30651650 w427951 National Kitchen in National Gallery at 1 St Andrew’s Road, unit 02-01.
sg c81895974 t17806127 KOMA at 10 Bayfront Avenue in the Shoppes, unit B1-67.
sg c17033188 w74866 RedDot in Dempsey, 25A Dempsey Road, unit 01-01 carpark A.
sg c17030629 w398872 Keng Eng Kee Seafood under its Chinese name 琼荣记海鲜 at 124 Bukit Merah Lane 1, unit 01-136.
sg c30647630 w1076612 Whitegrass in CHIJMES at 30 Victoria Street, units 01-26 and 27.
sg c17032955 t796940 Summer Pavilion under its Chinese name 夏苑 on level three of the Ritz-Carlton, 7 Raffles Avenue.
sg c136061867 w1076210 Republic Bar at 7 Raffles Avenue. The restaurants at that address have separate cards.
sg c121142884 w1076198 Restaurant JAG at the STPI address, 41 Robertson Quay, unit 02-02.
sg c31107700 w442250 Kinki at Customs House, 70 Collyer Quay, unit 02-02.
sg c140834921 w3996447 Offtrack at 34 North Canal Road, unit 01-01.
sg c17029779 w75245 East Coast Lagoon Food Village at 1220 ECP covers the whole food centre.
sg c31102868 w1253595 The North Bridge Road restaurant at number 787.
hk c15139077 w37337 Ozone on floor 118 of the Ritz-Carlton at 1 Austin Road West.
hk c17025760 w1081494 Épure in Ocean Centre, shop 403 on level four.
hk c130489059 w1081148 Rajasthan Rifles at the Peak Galleria, unit G01 at 118 Peak Road.
hk c47854140 d1722441 New Punjab Club on Wyndham Street at number 34 in the World Wide Commercial Building.
hk c17026408 w416514 Ho Lee Fook under its Chinese name 口利福 at 3–5 Elgin Street."""
if __name__=='__main__':
 log=[]
 for c,region in [('sg','singapore53'),('hk','hongkong38')]:
  d=getct(c,'r');add=[]
  for line in table.splitlines():
   city,k,j,reason=line.split(' ',3)
   if city!=c:continue
   o=d[k];v=vis[c][j]
   obj=dict(key=k,joint=j,kind='r',name=o['name'],native=o['name'] if re.search('[一-龥]',o['name'])else'',r=o['r'],v=o['v'],cat=['Restaurant'],addr=o['address'],url='https://you.ctrip.com/yougourmet/restdetail/'+region+'/'+k[1:]+'.html',listpage=o['listpage'],ratingpage=o['listpage'],date=o['date'],platform='c',source='Ctrip',foods=o.get('foods',[]),lat=None,lon=None)
   orig=candidates(c)[j]['obs']
   assert not any(p['platform']=='c' and p['key']!=k for p in orig)
   assert evaluate(c,'F',orig+[obj])
   add.append(obj)
   log.append([city,j,k,v['name'],o['r'],o['v'],o['listpage'],reason])
  print(c,len(add))
  Path(f'{c}.food.json').write_text(json.dumps(add,ensure_ascii=False,indent=1)+'\n')
 with open('foodjoins.tsv','w')as f:
  print('city','target','secondary','visit','rating','count','url','basis',sep='\t',file=f)
  for z in log:print(*z,sep='\t',file=f)
