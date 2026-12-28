"""Look only for previous refusal/success and public source snapshots. Ignore other agents' selections."""
from pathlib import Path
import re,sys
hosts=[x.encode() for x in sys.argv[1:]]
for root in [Path('../../atlas2'),Path('../log'),Path('../china/desk'),Path('.')]:
 paths=[p for p in root.rglob('*') if p.is_file() and ('raw'in p.parts or 'desk'in p.parts or re.search('unavailable|deny|access|refus|blocked|log$|attempt|robots|status|http|fail|request|transport|denial|failure',p.name,re.I)) and not re.search('guide|pick|discovery|ranking|ranked|books|selection|reviewed',str(p),re.I)]
 out=[]
 for p in paths:
  if p.stat().st_size>18000000:continue
  b=p.read_bytes().lower()
  for h in hosts:
   if h not in b:continue
   for m in re.finditer(re.escape(h),b):
    s=b[max(0,m.start()-100):m.end()+130]
    z=re.findall(rb'(?<![0-9])(?:20[0-9]|301|302|4[0-9]{2}|5[0-9]{2})(?![0-9])|block|redirect|robot|captcha|refus|denied',s,re.I)
    out.append((str(p),h.decode(),z))
 print(root,len(out),str(out[:15])[:745])
