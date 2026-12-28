from pathlib import Path
p=Path('v2.py')
s=p.read_text().replace('BENCH=4.65','BENCH=4.70\nCONFIRM=.15\nTESTS={"P":"Sense of place","L":"Local tradition","D":"Rare experience"}')
s=s.replace(' score=adj+bonus','')
s=s.replace(" serious=[s for s in low if 2*s['reviews']>=n or (s['rating']<4.0 and s['reviews']>=100)]"," serious=[s for s in low if s['reviews']>=100 and (s['rating']<3.5 or (s['rating']<4.0 and 4*s['reviews']>=n))]")
s=s.replace(" issues=[]"," verified=support>=2 and not anylow\n confirmation=CONFIRM if verified else 0.0\n score=adj+bonus+confirmation\n issues=[]")
s=s.replace(" if lead['rating']<4.3:issues.append('Largest listing below 4.3')"," if lead['rating']<4.2:issues.append('Largest listing below 4.2')\n if not any(s['rating']>=4.3 and s['reviews']>=100 for s in pairs):issues.append('No 4.3+ listing with 100 reviews')")
s=s.replace("4.3:issues.append('Combined rating below 4.3')","4.25:issues.append('Combined rating below 4.25')")
s=s.replace("if any(s is not lead for s in serious):issues.append('Substantial lower rating')","if serious:issues.append('Substantial lower rating')")
s=s.replace("issues.append('Score below 4.65')","issues.append('Score below 4.70')")
s=s.replace("verified=(support>=2 and not anylow))","verified=verified,confirmation=confirmation)")
marker=s.index('def work(')
s=s[:marker]+'''def visitor(c):
 values={}
 for line in manual(c,'why'):
  k,ch,why=line.split('|',2)
  assert ch in TESTS,(c,k,ch)
  assert k not in values,(c,k,'duplicate .why')
  values[k]=(ch,why)
 return values
def dropped(c):return {k:row.split('|')[-1]for row in manual(c,'drop')for k in row.split('|')[0].split()}
'''+s[marker:]
s=s.replace(" ref={x['key']for x in rr if x['key']not in focus and (x['key'] in extra or x['key'] in old and x['key']not in omit or any(p['rating']>=4.8 and p['reviews']>=1000 for p in x['pairs']))}"," ref={x['key']for x in rr if x['key']not in focus and (x['key'] in extra or x['key'] in old or any(p['rating']>=4.8 and p['reviews']>=1000 for p in x['pairs']) or x['v']>=5000 and x['r']>=4.2)}")
a=s.index(" print(c,'raw'");b=s.index(" for label,ks in",a)
s=s[:a]+""" why=visitor(c)
 selected=focus&why.keys()
 print(c,'raw',len(d),'pool',len(rr),'shortlist',len(focus),'approved',len(selected),'missing note',selected-guide.keys(),'missing routes/picks among eligible',rolls-focus,'ineligible why',why.keys()-focus)
 print(c,'unclassified',len(focus-why.keys()-dropped(c).keys()),'unapproved picks/routes',len(rolls-selected))
"""+s[b:]
s=s.replace("[('main',focus),('more',ref)]","[('main',focus),('more',ref),('selected',selected)]")
p.write_text(s)
