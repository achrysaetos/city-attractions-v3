from decide import *
def quick(c,g='S',state='Review',pat='',n=30):
 q=names(c,g,state)
 for i,x in enumerate(q):
  if pat and not re.search(pat,x['native']+x['name'],re.I):continue
  print(x['key'],(x['native'] or x['name'])[:n].replace(' ','_'))
if __name__=='__main__':
 quick(*sys.argv[1:])
