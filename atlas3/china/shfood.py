from decide import *
from details import from_gcj
import math
fs=json.load(open('desk/fstats-sh.json'));ta=json.load(open('desk/sh-ta-venue.json'))
def pointdist(z,lat,lon):
 if not all([lat,lon,z['lat'],z['lon']]):return 0
 return int(math.hypot((z['lat']-lat)*111000,(z['lon']-lon)*95600))
def facts(z):
 pair=' '.join([str(o['platform'])+str(o['r'])+'x'+str(o['v']) for o in z['obs']])
 chinese=next((fs.get(o['key'])for o in z['obs'] if fs.get(o['key'])),{})
 trip=next((ta.get(o['key'])for o in z['obs'] if ta.get(o['key'])),{})
 cyr=(chinese.get('public')or ['-'])[0][:4];tday='-'.join((trip.get('years')or ['-'])[:1])
 taddress=(trip.get('address') or {}).get('streetAddress','')
 cc=chinese.get('stats',{}).get('totalCount')
 cdist=pointdist(z,chinese.get('lat'),chinese.get('lon'))
 tpts=trip.get('geo') or {}
 tdist=pointdist(z,*from_gcj(float(tpts.get('latitude')or z['lat']),float(tpts.get('longitude')or z['lon']))) if tpts else 0
 vals=[z['key'],z['native'] or z['name'][:32],z['area'],z['addr'][:31],pair,'/'.join(chinese.get('foods',[])[:5]),str(cc or '-')+'@'+cyr, tday, taddress[:42],str(cdist or '-')+' '+str(tdist or '-')]
 return vals,cdist,tdist
def report(mode,regex,rows):
 for z in rows:
  if not re.search(regex,z['key']+z['name']+z['native'],re.I):continue
  vals,c,t=facts(z)
  if mode=='dist' and max(c,t)<260: continue
  if mode=='p':cols=(0,1,2,4,6,7)
  elif mode=='food':cols=(0,1,3,5,6)
  elif mode in ('address','dist'):cols=(0,1,3,7,8,9)
  else:cols=range(len(vals))
  print(' '.join(vals[i] for i in cols))
if __name__=='__main__':
 rows=names('sh','F')
 report(sys.argv[1],sys.argv[2]if len(sys.argv)>2 else '.',rows[int(sys.argv[3]) if len(sys.argv)>3 else 0:int(sys.argv[4]) if len(sys.argv)>4 else len(rows)])
