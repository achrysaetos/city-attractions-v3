from pool import *
def blind(c):
 arr,d=load(c);s=tsv(c+'.seeds.tsv');out=[];errors=[]
 for raw in Path(c+'.before').read_text().splitlines():
  block,sep,note=raw.partition('|')
  seq,keys=block.split(' ',1);span=list(map(int,seq.split('-')))
  for i in range(span[0],span[-1]+1):
   assert i==len(out)+1,(i,len(out))
   for k in keys.split():
    if k!='-'and k not in d:errors.append((i,k))
   out.append([i,s[i-1][0],s[i-1][1],keys,note or '-'])
 print('Total',len(out),'expected',len(s),'errors',errors,'unmatched',sum(1 for r in out if r[3]=='-'))
 if not errors:write(c+'.preliminary.tsv',out)
if __name__=='__main__':blind(sys.argv[1])
