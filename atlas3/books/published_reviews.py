"""Look for paired review figures explicitly attributed by editorial publishers.
An approximate, undated or editorial score cannot qualify on its own.
No changes to the frozen independent guide register."""
from second import *
import statistics
STAR=r'(?<![\d.])(?:[1-4][.]\d{1,2}|5[.]0)(?![.\d])'
CNT=r'(?<!\d)(?:\d{1,3}(?:[,，]\d{3})+|\d{3,6})(?![.,]?\d)'
SCORE=re.compile(STAR)
SIZE=re.compile(CNT)
ANCHOR=re.compile(r'google (?:rating|review|maps?|評分|點評|口コミ|マップ|評價)|ratings?(?![a-z])|review(?:ed|s)?(?: from| on)?|大[眾众][點点][評评]|評(?:分|論|価|價)|口コミ|[0-9,，.万萬] (?:人|件|票)|星(?:級|评)|則(?:評論|評價)|條(?:評論|評價)',re.I)
def discover(b):
 out=[]
 for i,txt in extract(b).items():
  g=b.guides[i]
  found=0
  for m in SCORE.finditer(txt):
   s=txt[max(0,m.start()-68):m.end()+68]
   if not SIZE.search(s)or not ANCHOR.search(s):continue
   hit=' '.join(txt[max(0,m.start()-90):m.end()+90].split())
   if g['publisher']=='TheSmartLocal'and 'Google Reviews'in s:continue
   found+=1
   out.append([i,g['publisher'],hit])
 group=Counter(k for i,k,v in out)
 print(b.c,len(out),str(group)[:355],flush=True)
 save(b.path/'pairleads.json',out)
 return out
if __name__=='__main__':
 for c in sys.argv[1:]:
  discover(Review(c))
