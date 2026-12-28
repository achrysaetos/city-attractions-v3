from pathlib import Path
from inspect_access import BASE
import re,sys,json
sites=['roketsu.com','doguyasuji.or.jp','hirakuza.net','aritsugu.co.jp','ichiharaheibei.com','nanzenji.or.jp','nijo-jocastle.city.kyoto.lg.jp','intosaihoji.com','sagano-kanko.co.jp','osakacastle.net','chion-in.or.jp','genkouan.or.jp','mel-coffee.jp','patisserie-gokan.co.jp','usj.co.jp','kunaicho.go.jp','kyoto-gosho.kunaicho.go.jp','ichizawa.co.jp','kyotosakeexperience.com','ippodo-tea.co.jp']
if __name__=='__main__':
 if len(sys.argv)>1:sites=sys.argv[1:]
 logs=[BASE/'books'/'denied.txt',BASE/'log'/'unavailable.tsv',BASE/'local_evidence'/'attempts.tsv',BASE/'books'/'ky'/'log'/'requests.tsv',BASE/'books'/'os'/'log'/'requests.tsv']
 for root in [BASE.parent/'atlas2',BASE/'log']:
  for p in root.rglob('*'):
   if not p.is_file()or p.stat().st_size>8000000 or re.search('tokyo|(^|/|[-_.])ty([/._-]|$)',str(p),re.I):continue
   if re.search('error|refus|blocked|denied|fail|access|log$|attempt|unavailable|^http|request|status',p.name,re.I):logs.append(p)
 results=[]
 for p in set(logs):
  if not p.is_file():continue
  for l in p.read_bytes().decode('utf-8','ignore').lower().splitlines():
   if not any(site in l for site in sites):continue
   v=re.findall(r'(?<![0-9])(?:[34][0-9]{2}|5[0-9]{2})(?![0-9])|blocked|unavailable|transport|failed|challenge|robot|refus|forbidden|access denied|captcha',l)
   if v or 'denied' in p.name or 'unavailable' in p.name:
    for site in sites:
     if site in l:results.append((site,p.name,' '.join(v)[:65]))
 print('Matching refusal patterns',list(dict.fromkeys(results))[:40])
 for p in (BASE/'japan'/'public').glob('*.meta'):
  s=p.read_text()
  if not any(h in s for h in sites):continue
  d=json.loads(s);u=d.get('url','')
  if re.search(r'tokyo|東京',u,re.I):continue
  print(u[:108],d.get('status'),str(d.get('error',''))[:70])
