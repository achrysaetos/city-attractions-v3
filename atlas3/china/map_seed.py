from query import *
def make(c):
 seeds=Path(c+'.seeds.tsv').read_text().strip().splitlines(); n=len(seeds)
 keys={o['key']:x['key'] for x in pool(c) for o in x['obs']}|{x['key']:x['key'] for x in pool(c)}
 for x,y,why in json.load(open('../pool/'+c+'.out.json')):
  if why=='Duplicate':keys[y['key']]=x
 rank=json.load(open('desk/'+c+'-matches.json'))
 mapping={}
 for line in Path('desk/'+c+'-edits.txt').read_text().splitlines():
  if not line or line.startswith('#'):continue
  index,data=line.split(' ',1)
  i=int(index);km,_,note=data.partition('|')
  k=km.strip() or '-'
  if k=='*':k=rank[str(i)][0][2]
  if i in mapping: print('Updated',i)
  kk=k.split()
  valid=' '.join(dict.fromkeys(keys.get(j,j) for j in kk))
  if valid!='-' and not all(t in keys for t in kk):print('check',c,i,k)
  if valid=='-' and not note:note='No separate, confidently matched listing in the reviewed sources.'
  mapping[i]=[valid,note or '-']
 if not mapping:return
 print(c,len(mapping),'of',n,'matched',sum(x[0]!='-' for x in mapping.values()))
 missing=sorted(set(range(1,max(mapping)+1))-set(mapping))
 if missing:print('missing',missing)
 out=['\t'.join([str(i),*mapping[i]]) for i in sorted(mapping)]
 Path(c+'.challenge.tsv').write_text('\n'.join(out)+'\n')
if __name__=='__main__':make(sys.argv[1])
