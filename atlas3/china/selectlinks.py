from log_discovery import *
from public import *
def collect(c,pattern):
 picks={}
 for u,t in dict(metadata(c)).items():
  if not u.startswith(('https://','http://')):continue
  if re.search(pattern,u,re.I):picks[urldefrag(u)[0]]=t
 return picks
if __name__=='__main__':
 c,mode,pt=sys.argv[1:4]
 urls=list(collect(c,pt).keys())
 if mode=='find':print(' '.join(u for u in urls))
 elif mode=='index':index_urls(sys.argv[4],urls)
 elif mode=='read':
  for u in groupurls(urls,.7):print(read(u,sys.argv[5] if len(sys.argv)>5 else None,int(sys.argv[4]) if len(sys.argv)>4 else 1200),flush=True)
 else:print(len(urls))
