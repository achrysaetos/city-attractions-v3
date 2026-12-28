from pathlib import Path
from collections import Counter
import json,math
cities='sh ty ky os sz bj tw hk sg'.split()
def process():
 results={};diff={}
 for c in cities:
  rows=json.loads(Path('release/'+c+'.dossier.json').read_text())['places']
  counts=Counter()
  filt=[e for e in rows if len(e['obs'])>=2]
  delta=[]
  for e in filt:
   r,v,b=e['r'],e['v'],e['base']
   score=(r*v+400)/(v+100)+.15*math.log2(v/b)
   one=v>=100 and r>=4.3 and score+1e-12>=4.7
   multi=e['met']
   assert e['obs'][0]['r']==r and e['obs'][0]['n']==v
   counts['paired']+=1;counts['lead']+=one;counts['full']+=multi
   counts['lose']+=one and not multi;counts['gain']+=multi and not one
   counts['both']+=one and multi;counts['none']+=not one and not multi
   counts['gainRanked']+=multi and not one and bool(e['rank'])
   counts['leadRanked']+=one and bool(e['rank'])
   counts['severe']+=one and not multi and e['severe']
   if one!=multi:delta.append((one,multi,score,e))
  results[c]=counts;diff[c]=delta
 return results,diff
if __name__=='__main__':
 results,diff=process()
 for c,ctr in results.items():
  print(c,dict(ctr))
  print('  −',','.join(t[3]['n'][:31]for t in sorted(diff[c],key=lambda x:-x[2])if t[0])[:124])
  print('  +',','.join(t[3]['n'][:31]for t in sorted(diff[c],key=lambda x:x[3]['rank'])if t[1]and t[3]['rank'])[:124])
 print(sum(results.values(),Counter()))
