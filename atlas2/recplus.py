from nearby import *
def update(c,f):
 q=[a for a in ct_rows(c,'s') if a.get('detailUrl') and a.get('districtName')==CN[c] and not re.search(r' · |演唱会|全国巡|音乐会|[0-9]{4}.*展|巡演|[《》]',a['poiName'])]
 q+=supplementary(c,'s')+supplement2(c,'s')
 q=[a for a in q if not Path('raw/ct/'+c+'/linked/'+str(a['poiId'])+'.json').exists() and 'you.ctrip.com/sight/' in a.get('detailUrl','')]
 q.sort(key=lambda a:-(a.get('commentCount') or 0))
 print(utc(),'additional candidates for',c,len(q),flush=True)
 for i,a in enumerate(q):
  pid=a['poiId'];dest='raw/ct/'+c+'/linked/'+str(pid)+'.json'
  if not a.get('detailUrl') or Path(dest).exists():continue
  out=f.page(dest,a['detailUrl'],facts,'at' if a['poiId']==75611 else None)
  if not out:continue
  if i%25==0:print(utc(),c,i,len(q),'new qualifying local shopping places',sum(qualifies(x,c) for x in collectshops(c)),flush=True)
if __name__=='__main__':
 f=Fetch(3.1)
 for c in sys.argv[1:]:update(c,f)
