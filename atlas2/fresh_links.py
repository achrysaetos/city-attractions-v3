from official import *
for c in sys.argv[1:] or list(CITIES):
 k0={q['key']for q in load('checks/baseline/'+c+'_final.json')}
 proved=set(' '.join(manual(c,'sites')).split())|{v.split('|')[0]for v in manual(c,'urls')}
 for k,u,a,r in info(c,300):
  if k in k0 or k in proved:continue
  print(c,k,a['name'][:18],urlsplit(u).hostname[:27],r['title'][:42])
