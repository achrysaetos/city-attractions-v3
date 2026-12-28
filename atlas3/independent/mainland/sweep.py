from audit import *
def dist(a,b):return 111195*math.hypot(a['lat']-b['lat'],math.cos(a['lat']*math.pi/180)*(a['lon']-b['lon']))
def compact(lst,*args):
 for i,r in lst:
  print(str(i)+str(r['g'])+' '+(r['native'] or r['name'])[:27],end=' | ')
 print()
def scan(c):
 d,o,di,s=get(c)
 print(c)
 print('wrong types')
 compact([(i,r) for i,r in enumerate(d) if r['allowed'] and r['g'] not in r['allowed'] and r['lat'] and r['v']>=100 and r['g']!='F'])
 print('F likely nonfood')
 compact([(i,r) for i,r in enumerate(d) if r['allowed'] and r['g'] not in r['allowed'] and r['lat'] and r['v']>=100 and r['g']=='F' and re.search('museum|theat|mall|park|show|concert|book|temple|gallery|road$|street$|club$|market|brewing|pub |Tea Room|tour|disney|\bbar$|\bshop$|\bspa$|馆$|宫$|楼$|宴$|会所|酒吧|餐厅秀|景区|美食街|广场$|礼品|商店|书店|市场|食品店|食品商店|点心铺|超市|专卖店', ' '.join(r['alt']),re.I)])
 print('eligible non-F no pin')
 compact([(i,r) for i,r in enumerate(d) if r['allowed'] and not r['lat'] and r['g'] in 'ASRE' and r['g'] in r['allowed']])
 print('long discrepancy')
 for i,r in enumerate(d):
  if r['state']!='Review':continue
  for a in r['obs']:
   if a.get('lat') and (l:=dist(a,r))>=750 and a['v']>=30:
    print(i,r['native'] or r['name'],int(l),a['name'][:18],a['v'])
 print('closure signals')
 for i,r in enumerate(d):
  if r['state']!='Review':continue
  for a in r['obs']:
   status=a.get('status','')
   m=re.search('暂停|停业|永久|闭馆|关闭|停运|不开放.{0,8}$|修缮|装修|施工|维护|冬季闭|营业时间待|暂不|CLOSED|TEMPORAR',status)
   if m and not (m[0].startswith('不开放') and re.search('周.|星期|特殊|每年',status)):print(i,r['native'] or r['name'],status[max(0,m.start()-12):m.end()+16])
 print('nearby overlapping')
 eligible=[(i,v)for i,v in enumerate(d) if v['state']=='Review']
 for i,r in eligible:
  for j,v in eligible:
   if j>=i or r['g']!=v['g'] or (l:=dist(r,v))>90:continue
   if r['g']=='F' and not re.search('酒店|hotel|mall|北京饭店',' '.join(r['alt']),re.I):continue
   print(i,j,int(l),r['native'] or r['name'],v['native'] or v['name'])
if __name__=='__main__':
 for c in ('sh','sz','bj'):scan(c)
