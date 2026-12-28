from intelligence import *
def newdocs(c,g,f,pick=''):
 dd=docmap(c);cit=rows(c+'.links')
 for d in load(c):
  k=d['key'];u=d['web']
  if d['state']=='Review' and d['g'] in g and u.startswith(('https://','http://')) and not k in dd and not re.search(r'(facebook\.|instagram\.|lin\.ee|line\.me|wa\.me|linktr\.ee|weibo\.|twitter\.|openrice\.|tiktok\.|stage[.])',u):
   if pick and not re.search(pick,d['name'],re.I):continue
   if 'fbclid=' in u:u=u.split('fbclid=')[0].rstrip('?&')
   u=u.replace('http://','https://')
   dd[k]=u;cit.append([k,u])
 savetab(c+'.links',cit)
 write_urls(f,[v for _,v in cit])
if __name__=='__main__':newdocs(*sys.argv[1:])
