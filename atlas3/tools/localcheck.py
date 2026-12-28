"""Review the local high-interest cohort by street, proximity, and name."""
from qc import *
def local(source=None):
 active=rx('checks/local-all.json');found=[]
 for x in sorted(active,key=lambda x:(-x['high'],x['key'])):
  name='raw/local/place-'+x['key']+'.json'
  if not (ROOT/name).exists() and x['high']<50:continue
  page=rx(name)if (ROOT/name).exists()else{}
  place=page.get('geo')or{}
  pin=[place.get(z)for z in ('latitude','longitude')]
  found.append({**x,'pin':pin,'label':page.get('name')or'','addrChecked':page.get('addr')or'','date':page.get('accessed','')[:10]})
 return found
def hits(a,o):
 base=o['pin']
 if None in base:return []
 out=[]
 for k in a.arr:
  ps=[(v['lat'],v['lon'])for v in [k,*k['obs']]if v.get('lat')]
  if not ps:continue
  d=min(loc(base,p)for p in ps)
  if d>85:continue
  out.append((d,k['key'],k['name'],k['addr'],k['area']))
 return sorted(out)
def run():
 a=Q('tw')
 for i,row in enumerate(local(),1):
  line=hits(a,row)
  if not row['pin'][0]:continue
  print(i,row['primary'],row['address'],' | '.join(str(d)+' '+k+' '+n[:45]for d,k,n,ad,ar in line[:3]))
if __name__=='__main__':run()

# Sorted by highest supplied blogger count, then guide ID. 60 is an additional address check only.
links="""d19346543 w4874527 - w79337 t12704066 w79371 - - - -
w117076 w2634955 - w436575 w441297 w528162 c13587834 d20053461 - -
w532787 t14057995 w3333844 d19405469 - - d18132842 - t19892812 w4884874
t10022096 t1818680 - w467493 - - - w506941 w1579977 -
w2331411 - t10423002 c17774767 t11045297 w440348 t7179505 t6139453 w429286 -
c18687405 t5824260 - - w398425 w2331555 - - - t6439941""".split()
notes={
4:'The name and the entrance agree. The directories give 10 and 10-1 on Roosevelt Road.',
6:'The pins coincide. The listed street numbers and streets differ, so the exact shop history needs more evidence.',
8:'Other nearby dessert shops cannot verify this ice shop.',
13:'A night market on the street does not establish the rating of the noodle restaurant.',
16:'The two Luoyang Street listings use numbers 67 and 69 and are seven metres apart. The diner and spelling agree.',
29:'The member of the Sunrise buffet group is at 58 Songren Road. The listings of other tenants have no bearing on it.',
30:'Mai Mien Yen Tsai at 106 Anxi Street also appears in the Bib Gourmand check.',
31:'The name and Grand Mayfull address distinguish the buffet from other dining rooms in the same building.',
34:'The takeaway at 105 Jilin Road is a separate dining decision from the restaurant at 162.',
38:'Both identify the steakhouse on the 45th floor at 68 Zhongxiao East Road, Section 5.',
42:'There are several food businesses at 108 Jihe Road. A shared address cannot establish a match for the specific stall.',
45:'A Japanese-style confectioner is mapped nearby. Identity of the shop under the English label needs confirmation.',
55:'The map pins and business name agree. The numbers on Xining Road differ.',
56:'The name and alley agree. One listing uses 34 on Lane 311 and the other 320. This may be a stall number.',
60:'The Yunnanese restaurant on Zhongshan North Road is shown on the other listing at 16 Jinzhou Street.'}
def link_local():
 data=local()
 checked=[]
 assert len(data)==len(links)==60
 for i,(row,k) in enumerate(zip(data,links),1):
  if i==60:assert '人和園'in row['primary']and row['high']<50
  else:assert row['high']>=50
  mode='gap'if k=='-'else'possible'if i in [6,45,55,56,60]else'direct'
  desc=notes.get(i,'I found no confirmed branch-level rating in the main pool.' if mode=='gap'else'The business name and location match, allowing for translated names.')
  best=max(row['pages'],key=lambda v:v['n']or 0)
  checked.append([row['key'],i,'Follow-up'if i==60 else 'Guide cohort',mode,k,desc,row['primary'],row['address'],best['r'],best['n'],best['link'],best['date'],row['link'],row['date'],*row['pin']])
 save('calibration/local-map.tsv',checked)

