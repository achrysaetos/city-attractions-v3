from newtop import *
def apply(codes):
 newpath=root/'new'
 for c in codes:
  arr=read(root/'checks'/f'{c}.add.json')
  omit={r[0]for r in tsv(root/'checks'/f'{c}.skip.tsv')}
  join=tsv(root/f'checks/{c}.similar.tsv')
  m={x[0]:x[1]for x in join}
  for o in arr:
   if o['key'] in m:o['joint']=m[o['key']]
  payload=[o for o in arr if o['key']not in omit]
  write(newpath/f'{c}.add.json',payload)
  print(c,len(payload),len(join),flush=True)
if __name__=='__main__':apply(sys.argv[1:]or names)
