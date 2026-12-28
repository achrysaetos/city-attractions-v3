from public import *
L=Path('raw/links');D=Path('raw/directory')
main={'sh':'China/cities/Huangpu+District','ty':'Japan/cities/Tokyo','ky':'Japan/cities/Kyoto','os':'Japan/cities/Osaka','sz':'China/cities/Futian+District','bj':'China/cities/Dongcheng+District','tw':'Taiwan/cities/Taipei','hk':'Hong+Kong/cities/country-Hong+Kong','sg':'Singapore/cities/Singapore'}
parts={'ty':['Shibuya','Shinjuku','Taito','Chuo','Minato','Chiyoda','Sumida','Toshima','Koto','Nakano','Meguro','Setagaya','Ota','Bunkyo','Suginami','Musashino','Shinagawa','Kita','Hachioji','Arakawa','Katsushika','Nerima','Machida','Koganei','Edogawa','Adachi','Chofu','Itabashi','Mitaka'], 'bj':['Beijing','Chaoyang+District','Haidian+District','Xicheng+District'],'sz':['Shenzhen','Nanshan+District','Luohu+District','Longgang+District'],'sh':['Shanghai','Pudong','Jing%27an+District','Xuhui+District','Changning+District']}
base='https://www.top-rated.online'
def tops(c):
 d=main[c];yield c,d
 for ix,k in enumerate(parts.get(c,[])):yield c+'-'+k.split('+')[0],d.split('/cities/')[0]+'/cities/'+k
def scan(codes,limit=1):
 f=Client(5.9)
 for i in range(limit):
  for c in codes:
   ls=list(tops(c))
   if i>=len(ls):continue
   k,slug=ls[i]
   if i==0:
    p=f.get(base+'/countries/'+slug+'/all',L/(k+'.json'),directories)
    if not p:continue
   u=base+'/countries/'+slug+'/all?scope=general'
   p=f.get(u,L/(k+'.general.json'),directories)
   print(k,len(p.get('rows',[])),p.get('title'),[x['category']for x in p.get('rows',[])[:3]],flush=True)
   if f.blocks:print('pause',f.blocks);return
if __name__=='__main__':scan(sys.argv[2:]or ['ky','os','sz','bj','sh','hk','sg','tw','ty'],int(sys.argv[1]))
