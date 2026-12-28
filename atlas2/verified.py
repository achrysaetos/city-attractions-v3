from official import *
def reviewed(c,omit='',maxn=350):
 chosen=[k for k,u,a,r in info(c,maxn) if k not in set(omit.split())]
 Path('edits/'+c+'.sites').write_text('\n'.join(chosen)+'\n')
 print(c,len(chosen))
def summary(c,n=350):
 rows=[(k,a['name'][:20],r.get('title','')[:29],urlsplit(u).netloc) for k,u,a,r in info(c,n)]
 for k,t,desc,host in rows:print(k,t,'|',desc,host)
if __name__=='__main__':
 for c in sys.argv[1:]:summary(c)
