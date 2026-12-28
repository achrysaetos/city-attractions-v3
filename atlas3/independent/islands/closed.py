from match import *
from difflib import SequenceMatcher
def screen(c,prior=False):
 d={}
 for k,a,t in json.loads(Path('../../candidate/'+c+'.out.json').read_text()):
  if t!='Closure flag':continue
  d[k]=d.get(k,[])+[a]
 shortlist=tsv(c+'.seeds.tsv')
 grps=[[i,k,name,ntext(s)]for i,(_,name,alts)in enumerate(shortlist,1)for s in [name]+alts.split('|') if len(s)>1 for k in [None]]
 closed=[(k,a['name'],ntext(a['name']))for k,vals in d.items()for a in vals]
 out={}
 for i,k,name,s in grps:
  for key,name2,s2 in closed:
   if len(s2)<3:continue
   if s==s2:rr=1
   elif s in s2 or s2 in s:rr=.63+.32*min(len(s),len(s2))/max(len(s),len(s2))
   else:continue
   if rr>.736 and rr>out.get(i,(0,))[0]:out[i]=(rr,key,name,name2)
 for i in sorted(out):
  _,k,a,b=out[i]; print(i,k,a,'>',b)
if __name__=='__main__':screen(sys.argv[1])
