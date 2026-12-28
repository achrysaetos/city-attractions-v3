from wl import *
HOME={'ty':('tokyo',104388),'os':('osaka',104390),'ky':('kyoto',104389),'bj':('beijing',104392),'sz':('shenzhen',104430),'sg':('singapore',104393),'hk':('hong-kong',104400),'tw':('taipei',104403),'nt':('new-taipei',104424),'tc':('taichung',104429),'ks':('kaohsiung',104437),'tn':('tainan',104455),'to':('taoyuan',1586390),'hc':('hsinchu',1586486),'hl':('hualien-city',1586570),'tt':('taitung-city',1586580),'ch':('changhua-city',1586595),'kl':('keelung',1586640)}
def anchor(city):
 var,id=HOME[city]
 return '/list/geoCategory/'+str(id)+'/top-things-to-do-and-attractions-in-'+var
def run(jobs):
 f=Fetch(2.65)
 for job in jobs:
  code,n=job.split(':')
  for city in code.split(','):
   home=anchor(city)
   path='raw/wl/'+city+'/'+str(HOME[city][1])+'.json'
   old={'tw':'wtyp','hk':'whk'}.get(city)
   seed=f.page(path,WBASE+home,wlparse,old)
   if not seed:continue
   if seed['geo'].lower().replace(' ','-')!=HOME[city][0]:
    print('Wrong city',city,seed['geo'],flush=True);continue
   wl_collect(city,home,int(n),f)
if __name__=='__main__':run(sys.argv[1:])
