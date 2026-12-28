"""Snapshot of the initial crosswalk of the guide and atlas searches."""
from decisions import *
import html,base64
labels=dict(zip('ASFRE',['Areas','Sights','Food & Drink','Shops','Experiences']))
def annotate(s):
 return {x.split('|')[0]:x.split('|')[1:] for x in s.strip().splitlines()}
manual=annotate("""c10520291|Xujiahui heritage precinct|Related mentions|Guides name Xujiahui, the cathedral and the park. A broad district or a single building gives only partial support for the particular walk from the historic library to the cathedral.
c10520035|Panlong Tiandi|No guide match|The atlas found the Xianghua Bridge and canalside walk in Qingpu. We found no matching place name in the recorded guide stops.
c10520131|Anfu Road|Added after comparison|The theatre, boutiques and bakeries give a separate reason to turn east at the end of Wukang Road. Its own reviews clear the Area threshold.
c80269|Shanghai Old Street|Relocation warning|The listing flags relocated shops. The old account of the shopping walk needs verification before recommending a trip.
c10523819|Sinan Mansions|Part of Sinan Road|The public lanes and villas are already a stop on Sinan Road. A critical account also suggests keeping the visit short.
t1979469|Duolun Road cultural street|Below threshold|Writer connections make an interesting walk. Its own listing falls short on rating and volume.
t1931999|Taikang Road|Part of Tianzifang|The lane entrances and galleries account for most of this street’s draw. The atlas treats them as one visit.
c94969|Wujiang Road|Visitor test|Enough reviews, but the rebuilt dining street has many familiar outlets. Older descriptions of street food need a new check.
t3374126|A.P. Plaza|Merged after comparison|Two differently spelled listings describe the same complex. Together they meet the two-platform rule. The South Bund Fabric Market offers a stronger trip for fittings.
w126525|A.P. Xinyang Fashion & Gifts Market|Same market as A.P. Plaza|Counted separately in the raw 59 records, then linked to A.P. Plaza. One visit in the revised review.
t612138|Changle Road|Below threshold|Several sources discuss the fashions and qipao shops. The street has only a small rating sample in the original data.
t543459|Old Town, Nanshi|Overlapping geography|The broad listing centres on the City God Temple area. The bazaar has its own walk. Other parts of the old city need current access checks.
w8514401|Jiashan Market|Below threshold|A small sample for the market. Stall dates and the permanent complex need separate checks.
t1979459|Hengshan Road|Below threshold|The earlier guide to nightlife does not by itself establish support for the whole street.
c90993|Thames Town|Visitor test|A long trip for replica streets. The bookshop in this district has a stronger independent case and its own entry.
t3692442|South Yunnan Road food street|Below threshold|The street’s own evidence is thin. Individual restaurants cannot supply its missing reviews.
c10559508|Moganshan Road|Part of a walk|The route between 1000 Trees and M50 already follows the street. The strongest draws are those two destinations.
t4178336|Hongmei Road leisure street|Below threshold|The small number of reviews leaves the current bar and restaurant strip uncertain.
c38333080|West Nanjing Road|Below threshold|The original shortfall was eight reviews on the high-rating path. Zhangyuan and the roastery are stops in this area.
t552358|Century Boulevard|Below threshold|The road spans several different destinations. Lujiazui has a more focused walk.
t1793337|Qipu Road wholesale clothing market|Conflicting evidence|The market has 144 reviews at 3.2 on the leading platform, triggering the low-rating veto.
t1793324|Xujiahui shopping district|Below threshold|The shopping and transport hub and the historic quarter are different visits. Only the heritage walk made the list.
t1979461|Fuzhou Road cultural street|Below threshold|Bookstores and art supplies are a plausible draw. More evidence is needed for the street.
w66871|Qibao Old Street|Within Qibao|The whole old town has separate evidence. The food and shopping street is best explored during that visit.
t543457|Maoming Road|Below threshold|Part of the street is on the route between Zhangyuan and the food stops of Jinxian Road.
t1193212|Hongqiao Pearl Market|Below threshold|The market has enough volume on the standard path. The leading rating is too low.
w37319|Caojiadu Flower Market|Check current site|Historical market descriptions are risky here. The small sample is also below the threshold.
t1793240|Chen Yi Square|Within the Bund|The statue and lookout help orient the promenade walk. There is little reason to make a separate trip.
t1793301|Jinze Ancient Town|Below threshold|A promising alternative for old bridges, with a very small review sample.
t1889823|Zhaojialou Ancient Town|Below threshold|An old-town listing with limited review support. Verify current access before planning a trip.
c103771620|Chuansha Ancient Town|Below threshold|The listing needs a larger audience to qualify. The historic town and the Disney resort are separate visits.
c28408248|Disneytown|Visitor test|The free restaurants and shops are useful around a park visit. The LEGO Store has a stronger case for a distinct stop.
w9392432|Wuzhong Market|Below threshold|The produce stalls fit a walk down Middle Wulumuqi Road, but the market itself has only five reviews here.
t3374146|1930s Street, People’s Square|Below threshold|The market-style passage has a small and weak review sample.
c10568708|Yuyuan Old Street|Within the bazaar|The broader bazaar walk already covers the area. The individual street has greater volume than its rating would suggest.
w126652|Red Town|Check current site|The historic arts district needs a current address and access check. The limited older rating record is weak.
t2220948|Hanxiang Water Expo Garden|Check category|Tagged as an Area by the initial screen. The guide lists a sight. Five reviews are too few under either test.
t2554735|Fuyoumen Commercial Building|Check category|The guide lists a shopping building. A broader market walk and an individual retail property would need separate evidence.""")
headings=annotate("""A23|Ferguson Lane · 武康庭|A courtyard at 376 Wukang Road. Its shops are an avenue for a deeper check on the Wukang walk.
A26|Huanghe Road · 黄河路|The Park Hotel bakery is a stop here. The whole restaurant street needs reviews of its own.
A32|West Bund · Xuhui waterfront · 徐汇滨江|The riverfront, Long Museum and West Bund Museum are separate visits. The whole walk is a priority gap.
A41|Fuxing Road · 复兴路|Check the precise section. Fuxing Park and the garden houses on West Fuxing Road are different visits.
A50|Zhouqiao Old Street · 嘉定州桥|A promising historic walk in Jiading. Search by the bridge, old street and historic district names.
A51|Wujiaochang · 五角场|A shopping district with many independently listed stores. Do not assign mall reviews to the streets.
A90|Yangpu flea market · 701 Longchang Road|Separate venue and market-day checks are needed for this address.
A133|Friday Muslim market|Several mentions trace back to one publisher family. The market and the mosque need separate evidence.
A176|Sijing Night Market|Distinguish the night market at Sibao Road from Sijing Ancient Town.
A179|Seoul Night Market · Hongquan Road|The named night market and the wider restaurant district may keep different hours.
A159|Wulumuqi Road · 乌鲁木齐路|The atlas takes in the middle section on its walk through the former French Concession.
A205|Xuhui riverside|This reference to Binjiang Avenue is on the Xuhui bank.
A252|West Fuxing Road · 复兴西路|Part of a planned walk near the end of Middle Wulumuqi Road.
A66|Dongtai Road antiques market|The market site was lost. A surviving road name can make a historical guide look current.
A164|People’s Square marriage market|A gathering in People’s Park. The park rating belongs to the park. Protect people’s privacy.
A180|BFC weekend market|The Bund Finance Centre is in the atlas, but a market day needs a separate schedule and evidence.""")
def build():
 keyu.clear();ab.clear();same.clear();why.clear()
 for f in sorted((home/'work/pass1').glob('*.txt')):parse(f.read_text(),f,override=f.name.startswith('z'))
 assert len(keyu)==len(units)
 h=defaultdict(list);rest=defaultdict(list);rels=defaultdict(list)
 for m in ms:
  if m['guide']not in direct:continue
  i=m['mention'];u=un[i];k=keyu[u]
  if ab[u]=='=':h[k].append(i)
  elif k in picked:rels[k].append(i)
  if m['topic']=='A'and (ab[u]!='='or pool[k]['g']!='A'):rest[(ab[u],k if ab[u]=='='else same[u])].append(i)
 def articleids(v):return sorted({byid[i]['guide']for i in v})
 def nw(v):return len({guides[z]['family']for z in articleids(v)})
 def related(ids):
  return [dict(id=i,g=byid[i]['guide'],z=byid[i]['sourceName'],detail=byid[i]['detail']) for i in ids]
 matrix=[]
 for g,name in labels.items():
  xx=[k for k,v in picked.items()if v['group']==g]
  matrix.append([g,name,len(xx),*[sum(nw(h.get(k,[]))>=n for k in xx)for n in [1,2,3]],sum(pool[k]['g']==g for k in h)])
 assert sum(x[3]for x in matrix)==107 and sum(x[-1]for x in matrix)==573
 data=[]
 for k in sorted(set(picked)|set(h)):
  p=pool[k];ids=h.get(k,[]);v=picked.get(k,{});g=v.get('group')or p['g']
  if not v and g!='A':continue
  note=v.get('why') or ''
  label=names[k]
  state='Both'if v and ids else 'Atlas only'if v else'Guides only'
  sub='Exact match' if ids else'No exact match'
  if k in manual:label,sub,note=manual[k]
  elif not v:raise ValueError(k)
  directLinks=related(ids);nearLinks=related(rels.get(k,[]))
  data.append(dict(k=k,n=label,l=v.get('native')or p.get('native')or'',g=g,s=state,b=nw(ids),t=sub,e=note,m=directLinks,y=nearLinks,star=f"{p['r']:.1f} / {p['v']:,}",link=p['url'],rank=v.get('rank'),a=v.get('area')or p.get('area')or''))
 for (style,u),arr in rest.items():
  lead=un[arr[0]]; k=keyu[lead]
  sub={'~':'Related only','?':'Ambiguous','!':'Historical','$':'Broad geography','-':'No record linked','=':'Other category'}[style]
  m=mstr(lead);note=why[lead]
  if u in headings:m,note=headings[u]
  elif style=='=':m=names[u];note='The original candidate was filed under '+labels[pool[u]['g']]+'. '+('Selected there.'if u in picked else 'It had no separate rank in the original atlas.')
  elif style=='-'and not note:note='The guide name has no confirmed standalone match in the original rating records. Current status and scope still need checking.'
  elif not note:note='This mention needs a closer check on the location and the intended visit.'
  data.append(dict(k=lead,n=m,l='',g='A',s='Other leads',b=nw(arr),t=sub,e=note,m=related(arr),y=[],star='',link='',rank=None,a=''))
 data.sort(key=lambda v:(-v['b'],v['n'].lower()))
 a=[z for z in data if z['g']=='A']
 assert Counter(v['s']for v in a)['Guides only']==36
 assert sum(byid[x['id']]['topic']=='A'for v in a for x in v['m'])==562
 assert len([v for v in data if v['s']=='Atlas only'])==39
 assert len([v for v in a if v['s']=='Both'])==23
 print(matrix,Counter(v['s']for v in a))
 return dict(rows=data,counts=matrix,pubs={k:{q:g[q]for q in 'publisher family title role url ageClass language'.split()}for k,g in guides.items()if k in direct})
if __name__=='__main__':
 d=build()
 p=(home/'area.html').read_text().replace('DATASET',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
 for key in ('dmsans','newsreader'):
  q=root.parent/'atlas2/fonts'/key
  p=p.replace(key+'_font',base64.b64encode(q.with_suffix('.ttf').read_bytes()).decode()).replace(key+'_lic',html.escape(q.with_suffix('.txt').read_text()))
 (root/'builds/Shanghai-Overlap.html').write_text(p)
