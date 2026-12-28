"""Check Calc printout text for missing or clipped venue names, reasons and advice."""
from pathlib import Path
import fitz,json,re
from collections import Counter
import unicodedata
def compact(x):
 x=unicodedata.normalize('NFKC',x)
 x=re.sub('[^0-9a-zA-Z]','',x)
 return x
def check():
 d=fitz.open('/tmp/atlas2-workbook/pdfproof/City-Atlas.pdf')
 city={json.load(open('release/'+c+'.dossier.json'))['meta']['city']:json.load(open(f'release/{c}_final.json')) for c in 'sh ty ky os sz bj tw hk sg'.split()}
 expected=Counter()
 errors=[]
 fields={'name':(62,255),'why':(680,916),'note':(916,1200)}
 for p in d:
  full=p.get_text()
  assert not any(x in full for x in ['###','#REF!','#NAME?','#VALUE!','Err:','�']),(p.number,full[:42])
  if 'Places by review score' not in full:continue
  letter=full.split('/')[0].strip()
  if letter not in city:raise KeyError(letter)
  rowlist=city[letter]
  w=p.get_text('words')
  order=[(int(a[4]),a[1])for a in w if a[0]<61 and a[4].isdigit() and a[1]>68]
  for i,(rank,y) in enumerate(order):
   row=rowlist[rank-1]
   assert row['rank']==rank
   expected[letter]+=1
   assert rank==expected[letter]
   for field,(x1,x2) in fields.items():
    if letter=='Taipei':x1,x2=(x1-18.73)*.9735+18.73,(x2-18.73)*.9735+18.73
    words=[a for a in w if x1<=a[0]<x2 and abs(a[1]-y)<16.1 and a[1]>64]
    guess=' '.join(a[4]for a in words)
    if compact(guess)!=compact(row[field]):
     errors.append((letter,rank,p.number+1,field,guess,row[field]))
 print('Printed pages',len(d),'city totals',sum(expected.values()),dict(expected),'exceptions',len(errors))
 for e in errors[:6]:print(e)
 assert sum(expected.values())==sum(map(len,city.values()))
 Path('checks/print_errors.json').write_text(json.dumps(errors,ensure_ascii=False,indent=1))
 assert not errors
if __name__=='__main__':check()
