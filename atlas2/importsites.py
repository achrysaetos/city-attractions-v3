"""Curated additions by key. Keep the original rating source regardless of visitor page."""
from v2 import *
from official import valid
import sgproof
from judgement import dictionary,write
from urllib.parse import urlsplit
from collections import defaultdict
import sys
def refresh():
 data=defaultdict(dict)
 for city in CITIES:
  out,urls=dictionary(city,'urls',True);data[city]=urls
 sections=['japan/other/cn','china/other/extra','taipei/other/jp']
 for path in sections:
  f=Path('agents/'+path+'/links.txt')
  if not f.exists():continue
  inc=0
  for row in f.read_text().splitlines():
   if not row.strip() or row.startswith('#'):continue
   c,k,u,reason=row.split('|',3)
   if k not in visitor(c):print('inactive',c,k);continue
   if not valid(u)or not u.startswith('https://'):print('bad',c,k,u);continue
   if k in data[c]:
    if data[c][k]!=u:print('manual',c,k,data[c][k][:94],u[:94])
    continue
   data[c][k]=u;inc+=1
  print(path,'added',inc)
 for k,n in [('w212852','novena'),('w212829','oldpolice'),('w19190','helix2'),('w212732','war'),('w212748','hawpar'),('d6306937','kwan'),('w212792','cathe'),('w427951','violetPage'),('t23613758','scent2'),('t27497331','sense2'),('d3650372','urban')]:
  item=sgproof.load(n)
  assert item['title'] and item['status']==200 and valid(item['link']) and k in visitor('sg')
  data['sg'][k]=item['link']
 if 'add' in sys.argv:
  for c,l in data.items():
   if l:write(Path('release/'+c+'.urls'),[k+'|'+v for k,v in l.items()])
if __name__=='__main__':refresh()
