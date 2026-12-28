"""Support the audit of otherwise strong listings withheld from the main screen."""
import json,csv
from pathlib import Path
from collections import defaultdict,Counter
def supplement(save,checks,lookup):
 before=json.loads(Path('checks/flagsummary.json').read_text())
 save('Before scoring.csv',['Destination','Excluded for','Unscored records','Would pass with this listing alone'],before)
 full=json.loads(Path('checks/flagfull.json').read_text())
 sources=defaultdict(list);notes={}
 for rec in checks:
  sources[rec[0].split('-')[-1]].append(rec[-1])
 for city,k,name,r,n,s,proof,why in list(csv.reader(Path('agents/china/other/reopening/screen.tsv').open(encoding='utf-8-sig',newline=''),delimiter='\t'))[1:]:
  notes[k]=why
 for k,why,link in [
 ('w79430','The outdoor exhibition ended on 31 August 2026. The indoor shop on level 7 has its own reviews.',''),
 ('w367690','The original Akihabara counter reopened on 26 November. Both listings matched the address and the visit passed both tests.',''),
 ('w1786710','The gallery changeover ended on 13 November. The gallery reopened with a new exhibition at the same address.',''),
 ('w5659968','The Hong Kong address is outside Shenzhen.',''),
 ('w393893','The Hong Kong address is outside Shenzhen.',''),
 ('w3050133','One outlet of a hotpot brand. The experience appears replaceable at its other locations.',''),
 ('w6051843','The status of this okonomiyaki bar remains unclear. Chitose and Ajinoya also serve the dish.',''),
 ('w403965','The upper-floor setting at Taipei 101 stands out. The former contact page and mall directory could not confirm continued operation.',''),
 ('w3752437','The mall links its history to a Novena site. Reviews may span a move, and the menu alone offers little reason for a detour.','https://shop.greatworld.com.sg/shop/hansang-korean-family-restaurant/'),
 ('w1904907','A November 2022 article places DurianBB at 462 Crawford Lane. It cannot establish whether the branch has reopened.','https://eatbook.sg/durianbb-buffet/'),
 ('w2626004','The Johor Bahru outlet is outside Singapore.',''),
 ('w2420441','The Jewel outlet lacks dated confirmation of a reopening or a visit specific to this branch.',''),
 ('w398876','The operator reports construction. Promenade access alone cannot establish that the garden is open.',''),
 ('w7372507','No clear reopening at this address or strong reason to seek out Korean cooking lessons specifically here.',''),
 ('w75246','The original Jurong Bird Park closed. Bird Paradise in Mandai has a different location and its own reviews.','https://www.mandai.com/en/bird-paradise.html'),
 ('w62248','Hotel listings fall outside the scope of the guide. A new operator would also need its own reviews.',''),
 ('w1964168','The National Gallery dining directory did not show this tenant when checked.','https://www.nationalgallery.sg/sg/en/visit/dine-shop.html'),
 ]:
  notes[k]=why
  if link:sources[k].append(link)
 result=[]
 for c,k,city,n,r,v,status,s,u,back in full:
  flag={'CLOSED_PERMANENTLY':'Permanent','CLOSED_TEMPORARILY':'Temporary'}[status]
  if k not in notes:assert c in ('sg','hk')and flag=='Permanent'
  why=notes.get(k,'The directory marks this outlet permanently closed. No verified return at the same address.')
  if back:
   row=next(x for x in lookup[c]['places']if x['k']==k)
   rank=row['rank']
  else:rank=''
  result.append([c+'-'+k,city,n,r,v,f'{s:.6f}',flag,'Restored'if back else 'Withheld',rank,why,u,*sources[k],*['']*(3-len(sources[k]))])
 assert Counter(x[7]for x in result)=={'Restored':2,'Withheld':61}
 save('Closure review.csv',['Record ID','Destination','Name','Stars','Reviews','Single listing score','Original closure flag','Decision','Published rank','Review note','Listing','Reference 1','Reference 2','Reference 3'],result)
