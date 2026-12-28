from audit import *
def brief(c,start=1,end=500,lim=3):
 rows=tsv(home/f'{c}.matches0.tsv')
 for r in rows[start-1:end]:
  print(r[0],r[1],*['%s:%s'%(x.split('=')[0],x.split(' ',1)[1].rsplit(' ',1)[0][:22]) for x in r[2:2+lim]])
if __name__=='__main__':brief(sys.argv[1],*(int(x) for x in sys.argv[2:]))
