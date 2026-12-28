from selected import *
def food(c):
 d,k,id,dis,f,r,e,l=stage(c)
 for z,p in l.items():
  if z not in k or p[1]!='F': continue
  v=k[z]; print(id[z],z,p[2],p[4],' '.join('%s%s/%d'%(a['platform'],a['r'],a['v'])for a in v['obs']),','.join(sum((a.get('foods',[]) for a in v['obs']),[]))[:32],p[6],p[7])
if __name__=='__main__':food(*sys.argv[1:])
