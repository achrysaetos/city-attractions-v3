import json,pathlib,collections
f=pathlib.Path
rows=[]
for city in ('ky','os','ty'):
 current=json.loads(f('../../candidate/'+city+'.json').read_text())
 idx={i['key']:x for x in current for i in x['obs']}
 idx.update({x['key']:x for x in current})
 selected={n[0] for n in json.loads(f(city+'.selections.json').read_text())}
 flags={i:act for line in f(city+'.flags.tsv').read_text().splitlines() for ids,act,_,_ in [line.split('\t')] for i in ids.split()}
 for num,(seed,res) in enumerate(zip(f(city+'.seeds.tsv').read_text().splitlines(), f(city+'.challenge.tsv').read_text().splitlines(),strict=True),1):
  i,ids,note=res.split('\t')
  assert int(i)==num
  matched={idx[k]['key']:idx[k] for k in ids.split() if k in idx}
  flagged={flags[k] for k in ids.split()+list(matched) if k in flags}
  before=selected.intersection(set(matched)|set(ids.split()))
  status='Linked to draft' if before else 'Candidate with band' if any(x.get('band') for x in matched.values()) else 'Candidate without band' if matched else 'No candidate link'
  details=' | '.join(k+' '+x['name'].replace('\t',' ').replace('\n',' ')+' '+str(x.get('band') or '-') for k,x in matched.items())
  rows.append([city,i,*seed.split('\t'),ids,note,details or '-',status,' '.join(sorted(before)) or '-',' '.join(sorted(flagged)) or '-'])
 print(city,collections.Counter(r[8] for r in rows if r[0]==city))
assert len(rows)==1283 and all(len(r)==11 for r in rows)
f('challenge_audit.tsv').write_text('City\tOrdinal\tCategory\tLead\tLocal aliases\tLocked observations\tOriginal caution\tMatched candidates and band\tDirect link status\tFrozen picks\tReview flags\n'+'\n'.join('\t'.join(r) for r in rows)+'\n')
