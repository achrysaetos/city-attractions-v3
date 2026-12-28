from eventcheck import *
def search(reg,idx='t',n=4,size=40):
 files={u:f"{f.stem}.{ix}" for f in Path('.').glob(idx+'*.urls')for ix,u in linksheet(f.stem).items()}
 rx=re.compile(reg,re.I)
 done=defaultdict(int)
 for u,source in files.items():
  text=cached(u)[1]
  if not rx.search(text):continue
  for ex in excerpts(u,reg,1,9,size):
   pattern=rx.search(ex)[0].lower();done[pattern]+=1
   if done[pattern]<=n:print(source,ex)
if __name__=='__main__':search(sys.argv[1],sys.argv[2]if len(sys.argv)>2 else 't',int(sys.argv[3])if len(sys.argv)>3 else 3)
