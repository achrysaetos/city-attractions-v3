"""Reopen selected decisions where a new pair or exact address changes the comparison."""
from siteedit import *
from newtop import record
source=ROOT/'independent/recover'
def extra_direct(a,pairs,verify=True):
 c=a.c
 out=[]
 for piece in pairs.split():
  ident,group,*linked=piece.split('/')
  name=c+'-'+ident
  original=rx(source/(name+'.original.json'))
  v=rx(source/(name+'.json'))
  doc=record(original,v)
  assert isinstance(doc,dict),(ident,doc)
  assert not doc.get('closed'),doc
  k=linked[0]if linked else ident
  if linked:
   assert k in a.d and a.d[k]['key']==k,(k,a.d.get(k,{}).get('key'))
   assert not any(z['key']!=ident and z['platform']=='g'for z in a.d[k]['obs']),k
   if a.d[k]['lat']and verify:assert loc((doc['lat'],doc['lon']),a.pins[k])<160,(ident,k,doc['addr'])
  doc['joint']=k
  assert ident not in a.d or a.d[ident]['key']==k,ident
  out.append(doc)
  a.put('types',[k,group])
  if not linked:a.pins[k]=(doc['lat'],doc['lon'])
  a.discovery([[group,doc['name'],doc['url'],doc['date'],'The individual listing matches the directory’s place identifier and gives '+str(doc['r'])+' out of five from '+(doc['printed']or str(doc['v']))+' ratings. Checked the location against '+str(doc.get('addr')or 'the venue marker').strip().strip('.')+'.',k]])
  print(c,k,ident,doc['r'],doc['v'],doc.get('addr','')[:71])
 a.append(out)
def features(a,only,folder='coverage-japan'):
 z=ROOT/'independent'/folder
 c=a.c
 match=set(only.split())
 todo={}
 for l in rows(z/f'{c}.proposals.tsv'):
  if l[0] in match:todo[l[0]]=l
 assert match==set(todo),match-set(todo)
 for l in todo.values():
  a.present('|'.join(l))
 pin=[l for l in rows(z/f'{c}.pins.tsv') if l[0]in match]
 for l in pin:
  a.put('pins',l);a.pins[l[0]]=(float(l[1]),float(l[2]))
 a.discovery([l for l in rows(z/f'{c}.discovery.tsv')if l[-1] in match])
def ky():
 a=Edition('ky')
 extra_direct(a,'d2390322/F/t3752642 d5645065/F')
 features(a,'d6066412 t3752642 d5645065')
 a.permits("""d6066412|Cutlet kitchen calendar|-|The Kyoto restaurant lists a break from 29 December 2026 through 3 January 2027. Confirm the serving day and allow time to queue.
t3752642|Lunch and holiday dates|-|No reservations. The kitchen lists lunch from 11 am to 3 pm. It plans to open on 30 December 2026 and close on 31 December.
d5645065|Coffeehouse calendar|https://tyrol.favy.jp/notices/113655|The coffeehouse lists a break from 30 December 2026 through 4 January 2027.""")
if __name__=='__main__':ky()
