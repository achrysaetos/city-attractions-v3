from rank import *
def add_lists(c,mode,lo,hi,f):
 ct_collect(c,mode,hi,start=lo,fetch=f)
 for i in range(lo,hi+1,10):
  need=[a for a in ct_rows(c,mode) if i<=a['page']<=min(hi,i+9) and a.get('commentScore') and a.get('commentCount')]
  qualified=[a for a in need if qualifies(dict(r=a['commentScore'],v=a['commentCount']),c)]
  top=sorted(qualified,key=lambda a:-(score(a['commentScore'],a['commentCount'],.2)))[:2]
  print('yield',c,mode,i,len(need),len(qualified),[(a.get('poiName') or a.get('name'),a['commentCount']) for a in top],flush=True)
def verify(c,mode,f,minsc=0):
 rows=ct_rows(c,mode)+supplementary(c,mode)
 need=[]
 for x in rows:
  if not x.get('commentScore') or not x.get('commentCount'):continue
  a=dict(r=x['commentScore'],v=x['commentCount'])
  if not qualifies(a,c) or get_score(a)<minsc:continue
  if ct_dfile(c,x['poiId']).exists():continue
  if x.get('districtId') and int(x['districtId'])!=int(re.search('[0-9]+',CT[c])[0]): continue
  if mode=='r' and re.search('麦当劳|肯德基|必胜客|汉堡王|^星巴克[（(]|^赛百味|^达美乐比萨|^德克士|^DQ冰淇淋|^棒约翰',x['name']):continue
  need.append(x)
 print(utc(),'additional',c,mode,len(need),minsc,flush=True)
 ct_fetch_detail(c,sorted(need,key=lambda x:-score(x['commentScore'],x['commentCount'],.2)),f)
if __name__=='__main__':
 f=Fetch(3.05)
 for job in sys.argv[1:]:
  c,mode,m,*q=job.split(':')
  if q:add_lists(c,mode,int(m),int(q[0]),f)
  else:verify(c,mode,f,float(m))
