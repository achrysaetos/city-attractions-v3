from v2 import *
def addjoins(c,pairs,reason):
 g,exc,ch=decisions(c)
 guide=get_guide(c)
 known=set(get_picks(c))|{q for r in get_routes(c)for q in r['ids']}
 seen=set();accepted=[]
 for row in pairs:
  a,b=row.split()
  a=g.get(a,a);b=g.get(b,b)
  if a in seen or b in seen:print(c,'dup',a,b);continue
  if a==b or a in exc or b in exc:continue
  if b in known or b in guide and a not in guide and a not in known:a,b=b,a
  if b in known:print('check route',a,b);continue
  if a in guide and b in guide:print('two guide',c,a,b,guide[a][1],guide[b][1])
  seen.update((a,b));accepted.append(' '.join((a,b)))
 if accepted:
  with open('edits/'+c+'.merge','a')as f:f.write('\n# '+reason+'\n'+'\n'.join(accepted)+'\n')
 print(c,'joined',len(accepted),reason)
def run(c,initial=False):
 rows=Path(f'checks/{c}.unjoined.tsv').read_text().splitlines()
 bulk=[]
 for row in rows:
  ind,code,body=row.split(' ',2);body=body.lstrip()
  if code in ['x','?']and not (initial and (int(ind)==8 and c=='hk' or int(ind) in [53,55,56,57]and c=='sg')):continue
  parts=body.split('|')
  vals=parts[0]
  if len(vals.split())!=2:print(repr(row));continue
  if initial and int(ind)<=(30 if c=='hk' else 57):bulk.append(vals)
  elif float(parts[2])>=94 and float(parts[1])<=95 and ' ' in parts[5] and '+' not in parts[5]:bulk.append(vals)
 addjoins(c,bulk,'Public profile IDs, name and location match')
if __name__=='__main__':
 for c in ['sg','hk']:run(c,'init'in sys.argv)
