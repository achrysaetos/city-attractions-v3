"""Read a few public named points from preserved OSM extracts, retaining address tags only."""
import io,struct,zlib,json
from pathlib import Path
from itertools import accumulate
here=Path(__file__).resolve().parent
def nums(s):
 n=d=0
 for x in s:
  n|=(x&127)<<d
  if x&128:d+=7
  else:
   yield n
   n=d=0
def fields(data):
 p=0
 while p<len(data):
  vals=[]
  for i in range(2):
   n=d=0
   while True:
    x=data[p];p+=1
    n|=(x&127)<<d
    if x&128:d+=7
    else:break
   vals.append(n)
  tag,n=vals
  if tag%8==0:yield tag//8,n
  elif tag%8==2:yield tag//8,data[p:p+n];p+=n
  else:raise Exception('wire',tag)
def decode(series):return accumulate((n>>1)^-(n&1) for n in nums(series))
def parts(file):
 with file.open('rb')as f:
  while True:
   b=f.read(4)
   if not b:break
   size=int.from_bytes(b,'big')
   h=dict(fields(f.read(size)))
   b=f.read(h[3])
   if h[1]==b'OSMData':
    body=dict(fields(b))
    if 3 in body:yield zlib.decompress(body[3])
    else:yield body[1]
def inspect(c,strings):
 bits=[x.encode() for x in strings]
 for block in parts(here.parents[1]/'atlas2/geo'/f'{c}.osm.pbf'):
  if not any(s in block for s in bits):continue
  groups=list(fields(block))
  table=[s.decode()for t,s in fields(dict(groups)[1])]
  targets={i for i,s in enumerate(table)if any(v.lower()in s.lower()for v in strings)}
  def emit(key,keys,vals):
   if not any(i in targets for i in vals):return
   tags={table[i]:table[j]for i,j in zip(keys,vals)if table[i].startswith(('name','addr:','cuisine','official_name'))}
   if 'name'in tags:result[key]=tags
  for t,group in groups:
   if t!=2:continue
   for sub,entry in fields(group):
    if sub==2:
     d=dict(fields(entry))
     if not d.get(10):continue
     tags=iter(nums(d[10]))
     for idx in decode(d[1]):
      pairs=[]
      for n in tags:
       if n==0:break
       pairs.append(n)
      emit('n'+str(idx),pairs[::2],pairs[1::2])
    if sub==3:
     d=dict(fields(entry))
     if d.get(2)and d.get(3):emit('w'+str(d[1]),list(nums(d[2])),list(nums(d[3])))
result={}
inspect('tw',['松竹園','人和園','有有1969','醉楓園','鍾家原'])
inspect('sz',['詠藜園','石記廚房','劉森記','Uncle Quek','Little Napoli','Hao Tang','Ba Yi','Bayi','Trusty Congee King'])
inspect('sg',['Un-Yang-Kor-Dai','Yhingthai','Jalan Sultan Prawn','Xiangyee','Seng Kee Black Chicken','A Noodle Story','Hoo Kee Bak Chang','Anglo Indian'])
(here/'osm_pins.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(result)
