from small import *
def display(c,g,mode=0,lo=0,bound=65,pat='',records=False):
 q=Q(c)
 for group in g:
  if mode==0:arr=[a for a in q.arr if a['g']==group and a['state']=='Review'and a['key']not in q.notes]
  elif mode==1:arr=[a for a in q.arr if group in a['allowed'] and a['g']=='X']
  elif mode==2:arr=[a for a in q.arr if group in a['allowed'] and a['g']!=group and a['key']not in q.notes]
  if pat:arr=[a for a in arr if re.search(pat,' '.join([a['name'],str(a.get('native','')),*a['tags']]),re.I)]
  arr=[a for a in arr if a['v']>=lo]
  print(c,group,len(arr))
  for a in sorted(arr,key=lambda x:-x['index'])[:bound]:print(a['key'],a['g'] if mode else '',a['name'][:33],a['r'],a['v'],a['area'] if records else'')
if __name__=='__main__':exec(sys.argv[1])
