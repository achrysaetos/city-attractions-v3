from rank import *
f=Fetch(3.3)
for c,k in [('sh','c27024999'),('sz','c26160384'),('bj','c11094745'),('bj','c11100575')]:
 a=all_rows(c).get(k)
 if not a:continue
 res=f.page(ct_dfile(c,int(k[1:])),a['url'],ct_detail)
 print(c,k,a['url'],str(res.get("record"))[:335],flush=True)
