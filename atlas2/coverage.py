from moreworld import *
districts='shinjuku shibuya chiyoda minato taito chuo koto toshima sumida bunkyo setagaya shinagawa meguro nakano ota edogawa suginami katsushika nerima arakawa kita adachi itabashi mitaka musashino tachikawa chofu hachioji machida tama'.split()
def wardlist():
 dt={}
 for r in Path('debug/ws0').read_text().splitlines():
  m=re.match('https://wanderlog.com/tp/([0-9]+)/([a-z-]+)-trip-planner$',r)
  if m and m[2] in districts and m[2] not in dt:dt[m[2]]=int(m[1])
 return dt
def whole(f,code,name,idx,lim):
 obj=f.page('raw/planner/'+code+'.json','https://wanderlog.com/tp/'+str(idx)+'/'+name+'-trip-planner',planner)
 if not obj.get('lists'):print('no attractions',name,flush=True)
 for home in obj.get('lists',[])[:1]:wl_collect(code,home,lim,f)
if __name__=='__main__':
 f=Fetch(2.8)
 for name,idx in towns.items():whole(f,'tw-'+name,name,idx,8)
 for c in ('bj','sh','tw','nt','tc','ks','tn'):
  wl_collect(c,anchor(c) if c!='sh' else WL['sh'],115 if c in ['sh','bj'] else 85 if c=='tw' else 32,f)
 for name,idx in wardlist().items():
  whole(f,'ty-'+name,name,idx,15 if name in districts[:8] else 6)
