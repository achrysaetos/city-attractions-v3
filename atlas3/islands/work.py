from places import *
def matchlines(c,mode='seeds',start=1,end=9999,threshold=0,hide=False):
 saved=json.load(open(f'{c}.{mode}.matches.json'))
 overrides={int(r[0]):r[1:] for r in rows(c+'.seed.edits') if r[0].isdigit()}
 for i,(key,rec) in enumerate(saved.items(),1):
  if i<start or i>end:continue
  matches=rec['matches']
  k0,r0,n0,a0=matches[0]
  if hide and (i in overrides or r0>=98):continue
  if mode=='ta' and int(key[1:]) and int(rec.get('v',threshold))<threshold:continue
  out=[]
  for j,(k,r,n,a) in enumerate(matches):
   if (r0>=98 and j and r<98) or (r0>=87 and j and (r<r0-7)) or (j==2 and r<77) or (j and r<65):continue
   out.append(''+str(j+1)+' '+k+' '+(str(round(r))+' '+n[:32] if r<99 else '= '+n[:32])+((' '+a[:6]) if (r>=90 and (j or not a)) else ''))
  print(key,rec['n'],'/',' | '.join(out))
def edits(c,mode='seeds'):
 saved=json.load(open(f'{c}.{mode}.matches.json'))
 existing={str(r[0]):r[1:] for r in rows(c+('.seed.edits' if mode=='seeds' else '.ta.edits'))}
 for line in sys.stdin:
  line=line.strip()
  if not line:continue
  if line[0]=='#':continue
  key,sel,*tail=line.split(' ',2);note=tail[0] if tail else '-'
  if mode=='ta' and key not in saved:key='t'+key
  qs=saved[key]['matches']
  k=' '.join(qs[int(s)-1][0] if s in ('1','2','3') else s for s in sel.split(','))
  existing[key]=[k,note]
 savetab(c+('.seed.edits' if mode=='seeds' else '.ta.edits'),[[k,*existing[k]] for k in saved if k in existing])
def mkchallenge(c):
 saved=json.load(open(c+'.seeds.matches.json'));df={r[0]:r[1:] for r in rows(c+'.seed.edits')}
 matches=[];datasets={d['key']:d for d in load(c)}
 for key,rec in saved.items():
  k,r,n,a=rec['matches'][0]
  if key in df:k,note=df[key]
  elif r<88:k='-';note='No reliable listing matched in the screened public records.'
  else:note='-'
  matches.append((key,k,note))
 savetab(c+'.challenge.tsv',matches)
 print(c,len(matches),Counter(k=='-'for _,k,_ in matches))
 print('unknown',[(i,k) for i,k,_ in matches if k!='-' and any(k2 not in datasets and k2 not in unavailable(c) for k2 in k.split())])
def shortlist(c,cat='ALL',state='Review',pattern=None):
 x=load(c);state=set(state.split(','))
 found=[d for d in x if (cat=='ALL' or d['g'] in cat) and (not state or d['state']in state or 'ALL' in state) and (not pattern or re.search(pattern,' '.join(d['alt']+d['tags']),re.I))]
 for d in sorted(found,key=lambda d:(d['g'],d['area'],-d['v'],d['key'])):
  print(d['key'],d['g'],d['area'][:7],d['r'],d['v'],d['allowed'] if d['state']!='Review' else '*',qnames(d)[:82],','.join(d['tags'])[:34])
def log(c,mode='seed'):
 x={d['key']:d for d in load(c)}
 for i,k,n in rows(c+'.challenge.tsv'):
  a,b,j=rows(c+'.seeds.tsv')[int(i)-1]
  print(i,b,'→',' | '.join(k2+' '+qnames(x[k2])[:35] for k2 in k.split() if k2 in x),n[:20] if n!='-' else '')
if __name__=='__main__':
 op,c=sys.argv[1:3];args=sys.argv[3:]
 if op=='match': matchlines(c,args[0],*[int(i) for i in args[1:]])
 if op=='edit':edits(c,*args)
 if op=='challenge':mkchallenge(c)
 if op=='list':shortlist(c,*args)
 if op=='log':log(c)
