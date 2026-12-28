"""Convenience routines for the follow-up review. Initial reader files remain immutable."""
from qc import *
from collections import defaultdict,Counter
class Edition(Q):
 def put(self,kind,*lines):
  r=[x.split('|') if type(x)==str else x for x in lines if x]
  amend(self.c,kind,r)
 def unique(self,kind,lines):
  path=f'staging/{self.c}.{kind}.tsv'
  v=rows(path)
  for r in lines:
   l=r.strip().split('|')if type(r)==str else list(r)
   if l not in v:v.append(l)
  save(path,v)
 def discovery(self,lines):
  self.unique('discovery',lines)
 def present(self,s):
  for l in s.strip().splitlines():
   if not l.strip():continue
   r=l.split('|')
   assert len(r)==10,r
   k=r[0]
   self.notes[k]=r[:9]
   self.put('picks',r[:9])
   self.put('why',[k,r[-1]])
 def append(self,docs):
  p=ROOT/f'staging/{self.c}.add.json'
  a={x['key']:x for x in rx(p)}if p.exists()else{}
  for o in docs:
   k=o['key'];a[k]=o
  p.write_text(json.dumps(list(a.values()),ensure_ascii=False,indent=1))
 def legs2(self,text):
  for s in text.strip().splitlines():
   if not s.strip():continue
   l=s.split('|')
   if len(l)!=3:print('Error',l[:1]);continue
   title,tip,path=l;keys=path.split()
   assert len(set(keys))==len(keys),(title,keys)
   assert all(k in self.notes for k in keys),(title,[k for k in keys if k not in self.notes])
   assert len(tip)<=424,(title,len(tip))
   self.put('walks',l)
   xy=[self.pins[k]for k in keys];print(title,*[loc(x,y)for x,y in zip(xy,xy[1:])])
 def features(self,s):
  r=[l for l in s.strip().splitlines()if l]
  for l in r:
   ks=l.split('|')
   assert len(ks)==4 and ks[0]in self.notes and ks[1] not in self.notes and (ks[1]=='-'or ks[1]in self.d),l
  self.unique('part',r)
 def more(self,s):
  for l in s.strip().splitlines():
   if not l.strip():continue
   k,i,address,reason=l.split('|')
   self.pin(k,i,reason)
   if address and address!='-': self.put('address',[k,address])
 def remarks(self,s,reason):
  for l in s.strip().splitlines():
   if not l.strip():continue
   k,text=l.split('|');self.edit(k,reason,tip=text)
 def permits(self,s):
  for l in s.strip().splitlines():
   if not l:continue
   k,label,url,why=l.split('|');url=self.notes[k][8] if url=='-' else url
   assert url.startswith('https://')and why,l
   self.put('access',[k,label,url,why])

