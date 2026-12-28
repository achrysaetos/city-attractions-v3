from eventcheck import *
import sys
def timeline(batch,show=18):
 urls=Path(batch+'.urls').read_text().splitlines(); stats=[]; pending=[]
 for i,u in enumerate(urls,1):
  f,b=paths(u); state='.' if not f.exists() else '+' if b.exists() else '-'
  if state=='.':pending.append(i)
  if f.exists():stats.append((f.stat().st_mtime,i,state,u.split('/')[2]))
 for t,i,s,h in sorted(stats)[-show:]:print(i,s,h)
 print(len(pending),'pending',pending[:6])
if __name__=='__main__':timeline(sys.argv[1],int(sys.argv[2])if len(sys.argv)>2 else 10)
