from selected import *
def keyed(c):
 d,k,idx,dis,f,r,e,l=stage(c)
 for g in 'ASRFE':
  print(g,' '.join(str(idx.get(z,z))+p[4][:10]for z,p in l.items()if p[1]==g))
if __name__=='__main__':keyed(sys.argv[1])
