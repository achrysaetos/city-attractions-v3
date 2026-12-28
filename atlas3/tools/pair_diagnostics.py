"""Report every directory reading able to change eligibility. Do not revise the screening to chase a rating."""
from assess import *
def diagnose(codes):
 allout=[]
 for c in codes:
  b=Casebook(c)
  chk=source_tests(b)
  print(c,'listing checks',len(chk),'matches',sum(z["state"]=='Matched'for z in chk),'reversals',sum(z["flip"]for z in chk),flush=True)
  for z in chk:
   z.update(reason=b.reasons.get(z['k'],'')[:126])
   change=z['flip'] or z['state']=='Matched'and z['v2']and (int(z['v2'])>=2*z['v']or int(z['v2'])<.5*z['v'])
   if change or z['active'] and z['status'] and z['status']!='OPERATIONAL':
    print(z['active'],z['sid'],z['name'][:28],z['status'],z['r'],z['v'],'→',z['r2'],z['v2'],z['flip'],z['reason'][:62],flush=True)
   allout.append(z)
 (root/'builds/proofs/').mkdir(exist_ok=True,parents=True)
 write(root/'builds/proofs/paired-checks.json',allout)
if __name__=='__main__':diagnose(sys.argv[1:]or names)
