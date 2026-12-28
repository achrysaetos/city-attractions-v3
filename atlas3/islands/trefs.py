from places import *
from extract import *
us=[];refs=[]
for k,u in rows('tw.links'):
 if re.search('stage\\.|lihi\\.|top-rated|taipeitravel|taipei101mall|hktripguide|gotripticket|benefitbrows|tdri.fonticket|lat=|lon=',u,re.I):continue
 try:paths(u)
 except:
  hh=urlsplit(u).netloc;u=u.replace(hh,hh.encode('idna').decode());paths(u)
 refs.append([k,u]);us.append(u)
savetab('tw.links',refs)
for i,n,u in rows('tw.travel.tsv'):
 if re.search('Beitou|Temple|Museum|Park|Trail|Market|Monast|Mountain|Rock|Guandu|Historical|Land Bank|Xinzhongshan|Observation|old|magic|statue|gallery|Mansion|Railway|Ximen|Garden|Flower|Shilin|heritage|Riverside|Tower|National|Office|Residence|Perform|Tea House|Zone|Memorial|Dadaocheng|Fortune|town|Botanical|Center|Valley|Longshan|Village|Taichung|Tianmu|Bo.?an|Zoo|Four Four|public assembly',n,re.I) and not re.search('New Taipei|Shihsan|Bali Old|Shenkeng|Tamsui|Sanxia|Shihfen|Pingxi|Yingge',n,re.I):us.append(u)
us+=['https://www.travel.taipei/en/attraction/details/1691','https://www.ymsnp.gov.tw/en/','https://www.npm.gov.tw/?l=2','https://www.dintaifung.com.tw/eng/','https://www.dintaifung.com.tw/eng/store_all.php','https://www.dintaifung.com.tw/eng/store.php','https://www.taipei-101.com.tw/en/observatory','https://www.taipei-101.com.tw/en/mall','https://www.sccp.taipei/','https://www.huashan1914.com/w/huashan1914_en/index','https://www.popoptaipei.com/','https://www.topologytravel.com/','https://www.likeitformosa.com/taipei-historic','https://tourmeaway.com/','https://www.taipeibikeworks.com/','https://taipeibikeworks.com/','https://taipeibiketours.com/','https://www.taipeibiketours.com/','https://www.redhouse.taipei/en','https://www.taiwanobsessed.com/taipei-night-markets/','https://www.taiwanobsessed.com/taipei-itinerary/','https://www.taiwanobsessed.com/beitou-hot-spring/','https://www.taiwanobsessed.com/yangmingshan-national-park/','https://www.taiwanobsessed.com/maokong-gondola/','https://www.taiwanobsessed.com/dihua-street/','https://www.taiwanobsessed.com/where-to-shop-in-taipei/']
write_urls('twlist1.txt',us)
