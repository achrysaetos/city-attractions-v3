from collections import Counter
from pocket import *
from pypdf import PdfReader
import fitz,sys
def strip(t):return ''.join(clean(t).lower().split())
def verify(a,f):
 r=PdfReader(f)
 doc=fitz.open(f);n=len(doc)
 assert n==len(r.pages)==sum(6+nsection(c) for c in a)+2 and [x[2]for x in doc.get_toc()]==list(range(1,n+1))
 byid={p.indirect_reference.idnum:j+1 for j,p in enumerate(r.pages)}
 alltexts=json.load(open(work/(f.stem+'.txt.json')))
 links=json.load(open(work/(f.stem+'.links.json')))
 labels=['index'];surplus={}
 for c in a:
  labels.extend([c]+[c+'p'+str(j) for j in range(nsection(c))]+[c+'r'+str(j) for j in range(5)])
  surplus[c]=[c+'r'+str(j)for j in range(5)]
  d={p['key']:p for p in obj(c)}
  for j,rte in enumerate(meta(c)['routes']):surplus[c+'r'+str(j)]=[mapurl(d[s])for s in rte['ids']]
 labels.append('notes')
 cnt=Counter();err=[];texts=[]
 for i,p in enumerate(r.pages,1):
  code=labels[i-1];alllinks=[u for j,u,*_ in links if j==i]+surplus.get(code,[])
  got=[];rects=[]
  for node in p.get('/Annots',[]):
   o=node.get_object()
   xy=o['/Rect'];assert 0<=xy[0]<xy[2]<=WIDTH and 0<=xy[1]<xy[3]<=HEIGHT,(i,xy)
   overlap=lambda a,b:max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
   for old in rects:
    if overlap(old,xy)>12:err.append((i,old,xy,'overlap'))
   rects.append(xy)
   if o.get('/Dest'):
    got.append(labels[byid[o['/Dest'][0].idnum]-1]);cnt['internal']+=1
   else:
    assert o['/A']['/S']=='/URI'
    uri=o['/A']['/URI'];assert uri.startswith('https://');cnt['external']+=1
    got.append(uri)
  assert Counter(alllinks)==Counter(got),(code,Counter(alllinks)-Counter(got),Counter(got)-Counter(alllinks))
  txt=strip(doc[i-1].get_text());texts.append(txt)
  for j,x,y,t,*_ in alltexts:
   if i==j and strip(t) not in txt:err.append((i,x,y,repr(t),'text not present'))
  assert '\ufffd' not in txt
  if i%10==0 or i<=2 or i==n:doc[i-1].get_pixmap(matrix=fitz.Matrix(1.35,1.35)).save('checks/mupdf-'+str(i)+'.png')
 print('inspected',n,'pages',cnt,len(alltexts),'text lines',len(err),'potential issues',err[:4],flush=True)
 for j,c in enumerate(a):
  d=obj(c)
  for i,v in enumerate(p for p in d if p['pick']):
   txt=texts[labels.index(c+'p'+str(i//PER))]
   for w in [v['name'],v['why'],v['note'],str(v['rating']),v['shown'],'#'+str(v['rank']),v['native']]:
    if strip(w) not in txt:raise ValueError((i,v['name'],w))
 assert not err,str(err[:9])
if __name__=='__main__':
 codes=sys.argv[1:] or CODES
 verify(codes,work/'proof.pdf' if sys.argv[1:] else Path('../outputs/city-atlas-revised/First-Visits.pdf'))

