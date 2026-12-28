from public import *
def write_urls(filename,urls):
 us=list(dict.fromkeys(urls));by=sorted(us,key=lambda x:us.index(x)+sum(t.split('/')[2]==x.split('/')[2] for t in us[:us.index(x)])*len(us));ua=[x for x in by if not paths(x)[1].exists()];open(filename,'w').write('\n'.join(ua)+'\n');print('Count',len(us),len(ua))
ta={'tw':('293913','Taipei'),'hk':('294217','Hong_Kong'),'sg':('294265','Singapore')}
def listpage(c,cat=''):
 g,slug=ta[c];return 'https://www.tripadvisor.com/Attractions-g'+g+'-Activities'+('-'+cat if cat else '')+'-'+slug+'.html'
if __name__=='__main__':
 us=[listpage(c,cat) for cat in ('','c26','c42','c41','c26-t142','c26-t144','c47-t34','c47-t76','c26-t143','c36','c52','c56','c42-t183','c42-t204','c42-t214') for c in ta]
 us+=['https://www.travel.taipei/en/attraction/all-regions?page='+str(n) for n in range(1,24)]
 us+=['https://www.travel.taipei/en/attraction/details/'+str(n) for n in (1691,469,524,2230)]
 us+=['https://www.klook.com/en-SG/city/6-singapore-things-to-do/','https://www.taiwan.net.tw/','https://www.had18districts.gov.hk/','https://www.hk-place.com/','https://www.amo.gov.hk/en/heritage-trails/index.html','https://www.heritage.gov.hk/en/','https://www.hiking.gov.hk/','https://www.gohk.gov.hk/en/index.php','https://www.hongkongheritage.com/','https://www.hongkongextras.com/','https://www.geopark.gov.hk/en/','https://www.neа.gov.sg/our-services/hawker-management/overview'.replace('а','a'),'https://www.roots.gov.sg/places/places-landing/heritage-trails']
 write_urls('guides2.txt',us)
