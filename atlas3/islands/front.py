from intelligence import *
from urllib.parse import urlsplit,urlunsplit
def preload(c,ty,target,restrict=''):
 dd=docmap(c);cite=rows(c+'.links');queue=[]
 seen=set(dd.values());n=0
 for d in load(c):
  k=d['key'];u=d['web'].strip()
  if d['state']!='Review' or d['g']not in ty or not u.startswith(('https://','http://')) or k in dd:continue
  if restrict and not re.search(restrict,d['name']+' '+k,re.I):continue
  u=u.replace('http://','https://')
  dom=urlsplit(u).netloc
  if not re.fullmatch(r'[A-Za-z][a-zA-Z0-9\-.]+',dom):continue
  if re.search('facebook[.]|instagram[.]|imenu[.]|twitter[.]|booking[.]|inline[.]app|line[.]me|wa[.]me|linktr[.]ee|linkin[.]bio|openrice[.]|weibo[.]|tiktok[.]|top-rated[.]online|bit[.]ly|goo[.]gl|oddle[.]me|[.]link/|hotels[.]com|wechat[.]|\bshort[.]|twtr[.]|maps[.]google|tinyurl|chope[.]co|booking|opentable|telegram[.]|t[.]me/|t[.]co/|(/pay|/login|/member|/authenticate|/sign|/account|/admin|/order|/privacy|/reserve|/reservation|/checkout|/cart)(/|[?.]|$)',u,re.I):continue
  u=re.sub('[?&](utm_|fbclid|gmb|y_source|source=|refid=|SRC=|tracking=|trk=|campaign=|mcid=|cid=|origin=|src=loc).*','',u,flags=re.I)
  m,b=fetch(u)
  cite.append([k,u])
  if u in seen or m.get('code'):continue
  queue.append(u);seen.add(u);n+=1
 savetab(c+'.links',cite);write_urls(target,queue)
if __name__=='__main__':preload(*sys.argv[1:])
