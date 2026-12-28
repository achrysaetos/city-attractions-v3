from audit import *
def convert(c,suffix='matched',initial='matching'):
 data,outs,dis,s=get(c)
 arr=[]
 for i,line in enumerate((home/f'{c}.{initial}').read_text().splitlines(),start=1):
  ls=line.split(' ',2); assert int(ls[0])==i,(i,line); k=ls[1]
  rec=[data[int(j)] for j in k.split(',')] if k!='-' else []
  ids=' '.join(r['key'] for r in rec) or '-'
  assert len(ls)==3
  arr.append([i,ids,ls[2]])
 assert len(arr)==len(s),(len(arr),len(s))
 output(home/f'{c}.{suffix}.tsv',arr)
 print(c,len(arr),'no match',sum(x[1]=='-' for x in arr))
if __name__=='__main__':
 for c in sys.argv[1:]: convert(c)
