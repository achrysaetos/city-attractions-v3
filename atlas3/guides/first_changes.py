"""Initial interventions as a result of investigating the Shanghai comparisons."""
from decisions import *
from qc import Q,amend,save as writet
c='sh';a=Q(c)
def replace(s,r):amend(c,s,r)
def keepers(s,fun):
 q='../staging/sh.'+s+'.tsv'
 writet('staging/sh.'+s+'.tsv',[x for x in rows(q)if fun(x)])
def info(refs):
 q='staging/sh.discovery.tsv';lines=rows('../'+q)
 for g,n,ids,note,k in refs:
  for i in ids.split():
   url=guides[long(i)]['url']if i.isnumeric()else i
   r=[g,n,url,'2026-12-27',note,k]
   if r not in lines:lines.append(r)
 writet(q,lines)
def first():
 k='c10520131'
 replace('picks',[(k,'A','12','Anfu Road','安福路','Theatre and independent shops','A theatre shares this short street of garden houses with fashion boutiques and bakeries. The shopfronts change from one narrow plot to the next.','Start at Wukang Road and go east. Check the bill at the Shanghai Dramatic Arts Centre, then browse the shop windows on the way to Baker & Spice at 195.','https://www.mapple.net/global/POI/91300002/')])
 replace('why',[(k,'Guide comparison. Wukang Road ends here. The theatre, small shops and bakeries form a separate eastbound walk to Middle Wulumuqi Road, which has its own street rating.')])
 replace('address',[(k,'徐汇区安福路与武康路交叉口'),('c131917111','浦东新区世博文化公园东游客服务中心，近世博大道站')])
 keepers('part',lambda r:r[1]!=k)
 a.pin(k,'n603891408','West end of the walk, where Anfu Road meets Wukang Road.')
 a.pin('c131917111','w1388203602','East visitor centre near Shibo Avenue station. This point is on the approach to the park, east of the original interior pin.')
 a.edit('c131917111','The east visitor centre is an identifiable arrival point a short walk from Shibo Avenue station.',tip='Walk from Shibo Avenue station to the east visitor centre. Pick a route past the Expo buildings to the lake and ask about access to Twin Hills.')
 a.drop('c20464099','The branch menu supports beef, tripe and tofu skin. We could not verify the salted egg beef balls or a special service that would justify choosing this Chongqing chain over other hotpot shops.')
 replace('walks',[('Wukang to Wulumuqi','Start opposite the narrow end of Wukang Mansion. Follow Wukang Road north, turn east onto Anfu Road for the theatre and bakeries, then turn south on Middle Wulumuqi Road. Pass the produce stalls and finish by the walled gardens on West Fuxing Road.','c10559490 c10520131 w66191')])
 info([('A','Anfu Road','45','Distinguishes the cafés and small shops on Anfu Road from the residential architecture of Wukang Road.',k),
 ('A','Anfu Road','787','The theatre, older homes and boutiques share the same walkable street.',k),
 ('A','Anfu Road','607','A recent local walking guide includes the street among the lanes with older villas, cafés and local shops.',k),
 ('A','Anfu Road','422','The Anfu Road bakery is at no. 195, between the theatre and Middle Wulumuqi Road.',k),
 ('A','Shanghai Dramatic Arts Centre','https://www.openstreetmap.org/way/1158212666','The theatre is east of the Wukang Road junction, near the start of this walk.',k),
 ('A','Anfu Road bakery','https://www.openstreetmap.org/node/4675863489','A second anchor for the eastbound walk on Anfu Road.',k)])
 # Two review pages use different spellings. Their addresses identify the whole market.
 m='t3374126'
 replace('join',[(m,'w126525')])
 a.pin(m,'n14059298677','Underground market beside Line 2 at the Science and Technology Museum station. Use the underground concourse, not the museum entrance.')
 replace('address',[(m,'浦东新区世纪大道2002号，上海科技馆地铁站地下')])
 replace('rename',[(m,)])
 info([('A','A.P. Plaza',pool[m]['url'],'Tripadvisor identifies the plaza inside Kejiguan station at 2002 Century Avenue. Its title uses the spelling Yinyang.',m),
 ('A','A.P. Plaza',pool['w126525']['url'],'The Google listing gives 2002 Shiji Boulevard at the Science and Technology Museum. Another Google record is for the clothing and tailoring section only.','w126525'),
 ('A','A.P. Plaza','https://goshopshanghai.com/yatai-xinyang-fashion-and-gift-market-2-7.html','The guide connects the Xinyang and Plaza names to the same underground shopping complex at the station.',m),
 ('A','A.P. Plaza','164','The market is beneath the station, with clothing and accessory vendors and extensive imitation goods.',m),
 ('A','A.P. Plaza','644','Bargaining and the choice of tailors are the chief attractions alongside imitation goods.',m)])
 replace('reject',[(m,'Two listings identify the same underground market and clear the two-platform threshold together. The main draws are bargaining over imitation goods and comparing tailoring. For fittings, the South Bund Fabric Market gives a stronger reason for a trip.')])
if __name__=='__main__':first()

