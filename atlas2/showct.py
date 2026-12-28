import re,sys
for c in sys.argv[1:]:
 for i,v in enumerate(open('checks/'+c+'.ctcomp')):
  head,cand=v.strip().split('|',1)
  k=head.split(' ')[0]
  n=re.search(r'^\w+ (.*?) \d[.]\d/\d+ ',head)
  print(k,n[1][:17] if n else head[:26], (cand.split('/')[0][:43] if cand else ''))
