from sgpick import *
def parks(ks):
 for k in ks:
  if k=='np':parks([i for i in getdocs() if i.startswith('np_')]);continue
  s=guide(k)
  if 'Park Detail Jump' in s:s=s.split('Park Detail Jump')[-1]
  if not s or len(s)==2427:continue
  print(k,len(s),s[:24])
  for pat in [r'(?:temporary |partial |temporarily )?clos(?:ed|ure)|maintenance|upgrade|affected areas|works (?:are|in)']:
   found=[]
   for q in re.finditer(pat,s,re.I):
    t=s[max(q.start()-36,0):q.end()+92]
    if ('weather' in t.lower() or 'nearest park' in t.lower() or 'park closed' in t.lower()) and '202' not in t:continue
    if len(found)==int(os.getenv('N',2)):break
    found.append(t)
   print(' | '.join(found))
if __name__=='__main__':parks(sys.argv[1:])
