from assist import *
def range_select(s):
 out=[]
 for x in s.split():
  if '-' in x:
   l,r=map(int,x.split('-'));out.extend(range(l,r+1))
  else:out.append(int(x))
 return out
def combine(c,keep):
 d=all_rows(c);old=candidates(c,d);m,e,h=decisions(c)
 frozen=Path('logs/'+c+'.second').read_text().splitlines()
 ww=[]
 for i in range_select(keep):
  parts=frozen[i-1].split()
  line=parts[:2]
  a,b=line
  if a not in d or b not in d:print('missing',line);continue
  if m.get(b,b)==a:continue
  if m.get(b,b)!=b:print('already grouped',i,a,b,m.get(b))
  obs=next(x for x in old if x['key']==a)
  if qualifies(d[b],c) and d[b]['v']>=obs['v']:print('new primary',i,a,b)
  ww.append(' '.join(line))
 append(c,'merge',ww)
 new=candidates(c,d)
 oldidx={x['key']:x for x in old[:300]}
 newidx={x['key']:x for x in new[:300]}
 print(c,len(ww),'adds',(newidx.keys()-oldidx.keys()),'drops',oldidx.keys()-newidx.keys())
 for k in newidx.keys()&oldidx.keys():
  x,y=oldidx[k],newidx[k];di=distance([x['lat'],x['lon']],[y['lat'],y['lon']])
  if di>90 or x['primary']!=y['primary']:print(k,x['primary'],y['primary'],int(di),x['name'][:28],y['name'][:27])
def show(c,start=1,end=200,chars=21):
 for i,l in enumerate(Path('logs/'+c+'.second').read_text().splitlines(),1):
  if start<=i<=end:
   a,b=l.split(' | ',1);n,m,dist,s,*z=a.split();name=' '.join(z)
   print(i,dist,name[:chars],b.rsplit(' ',1)[0][:chars])
if __name__=='__main__':
 c=sys.argv[1]
 if sys.argv[2]=='+':combine(c,' '.join(sys.argv[3:]))
 else:show(c,*map(int,sys.argv[2:]))

