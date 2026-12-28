from intelligence import *
def main(c,keys,pattern):
 d=docmap(c)
 for k in keys:
  if k not in d:continue
  u=d[k];m,b=fetch(u)
  print(k, [(a[:18],i) for i,(a,v) in enumerate(links(u)) if re.search(pattern,a,re.I) and len(a)<30 and v.startswith('https://')][:14] )
def add(c,strings,out):
 d=docmap(c);rs=rows(c+'.links')
 seen={v for u,v in rs}
 vlist=[]
 for item in strings:
  key,nums=item.split(':')
  ll=links(d[key])
  for i in nums.split(','):
   a,u=ll[int(i)]
   if u not in seen:
    rs.append([key+'_'+i,u]);vlist.append(u);seen.add(u)
    print(key+'_'+i,a[:22],u[:70])
 savetab(c+'.links',rs);write_urls(out,vlist)
if __name__=='__main__':
 typ,c,*ar=sys.argv[1:]
 if typ=='show':main(c,ar,os.getenv('PAT','址|關於|交通|參觀|服務|預約|現場|入場|展覽|歷史|導覽|園區|概況|簡介|英語|介紹|沿革|開放|規則|[Vv]isit|Opening|Hours|Contact|Collections|About'))
 if typ=='add':add(c,ar[1:],ar[0])
