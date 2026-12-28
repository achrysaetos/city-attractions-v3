from official import *
import look
def investigate(c,checks):
 d=all_rows(c)
 for k,pat in checks.items():
  u=valid(d[k].get('website') if k in d else k if k.startswith('https://') else None)
  if not u:continue
  print(k,u,flush=True)
  s=look.check(u)
  print(s[:123],['...'+s[max(0,m.start()-26):m.end()+43]for m in list(re.finditer(pat,s,re.I))[:5]],flush=True)
if __name__=='__main__':
 investigate('ty',{'w118621':'北展望|休室|休館|工事','w1072711':'PARCO|パルコ|渋谷','w4450333':'療|施術|リラク|treatment|体験','d6574464':'lamb|ラム|beef','w958':'オープン|休館','w126866':'見学|構内','w9129711':'販売|浅草','w1410298':'閉|休み|予約','w6751913':'閉店|移転|休業'})
