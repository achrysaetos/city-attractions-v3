from pathlib import Path
import json,re,sys
for f in Path('public').glob('*.json'):
 d=json.loads(f.read_text())
 if sys.argv[1] not in d['url']:continue
 print(d['url'])
 for u,l in d.get('single_card_notes',{}).items():
  if 'Staycation' in l or '包車' in l or '巴士' in l:continue
  print(u.split('/activity/')[-1][:64],l[:92])
 for u,l in d['links'].items():
  if '/zh-HK/' in u and '/activity/' not in u and '/hotels/' not in u and '/high-speed-rail/' not in u and '/china-high-speed-rail/' not in u and '/blog/' not in u:print('ref',u.split('/zh-HK/')[-1],l[:28])
