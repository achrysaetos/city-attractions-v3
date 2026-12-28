from eventcheck import *
import gzip
def look(expr,files=None):
 if files is None:files=LISTS
 allu=set();words=[x.encode() for x in expr.split('|')]
 for f in files:
  d=linksheet(str(f).split('.urls')[0])
  for i,u in d.items():
   if u in allu:continue
   allu.add(u);t=gzip.open(paths(u)[1]).read()
   candidates=[w.decode() for w in words if w in t]
   if not candidates:continue
   try:a=excerpts(u,'|'.join(candidates),1,18,78)
   except:continue
   if a:print(str(f)[:-5],i,u.split('/')[2],*a)
if __name__=='__main__':look(sys.argv[1])
