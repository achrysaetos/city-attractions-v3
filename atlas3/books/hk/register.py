"""Construct the independent register from an edited guide selection. No access to existing candidates."""
from outline import *
import html as htmltext
import csv,unicodedata as ud
GUIDES={}
LEADS=[]
SKIP={}
CHECK=[]
def compress(t):
 return clean(re.sub(r'[\u200b-\u200f\u202a-\u202e\0-\x08\ufeff]','',htmltext.unescape(str(t or ''))))
def norm(x):return ''.join(ch for ch in ud.normalize('NFKD',x.casefold()).replace('’','')if ch.isalnum())
def terms(v):return [compress(y)for y in re.split(r'\s*(?:\|| / )\s*',v.strip(' |'))if compress(y)] if isinstance(v,str)else list(v)
@lru_cache
def info():
 return {k:(pub,kind)for f in ('start.tsv','extra.tsv','third.tsv','more.tsv','publishers.tsv')for k,pub,kind,url in rows(f)}
def press(t):
 # preserve date precision. No inference of month/day from ambiguous strings
 if not t:return ''
 if re.match(r'^(?:19|20)\d\d-\d\d',t):return t[:10]if re.match(r'^\d{4}-\d{2}-\d{2}',t)else t[:7]
 m=re.search(r'\b(?:19|20)\d\d\b',t)
 return m[0]if m else ''
def source(n,date='',changed='',title='',lang='en',kind='',note='',take='',tier='Guide',parts=(),by=''):
 n=str(n);t,k,p,u,s,_,head,length=idx()[n];pub,defkind=info()[p]
 d=article(n);m={(v.get('name')or v.get('property')):v.get('content') for v in d.xpath('//meta[@content]')}
 date=date or press(m.get('article:published_time'))
 changed=changed or press(m.get('article:modified_time')or m.get('og:updated_time'))
 by=by or m.get('author')or m.get('article:author')or ''
 if by.startswith('http'):by=by.rstrip('/').split('/')[-1].replace('-',' ').title()
 if p=='SM'and not date:
  dt=d.xpath('//time/@datetime')
  if dt:date=press(dt[0])
 if p=='RA'and not date:
  dt=d.xpath('//article//time/@datetime')
  if dt:date=press(dt[0])
 if p=='TI':
  h=re.search(r'Last updated on ([A-Z][a-z]{2})[a-z.]* (\d{1,2}), (\d+) by ([^|\-]{2,44}) -',string(d))
  if h:
   changed=datetime.datetime.strptime(' '.join(h.group(1,2,3)),'%b %d %Y').strftime('%Y-%m-%d')
   by=h[4]+' (update)'
 if p in {'SM','TI'}and not date and not changed:
  stamps=d.xpath('//*[contains(@class,"date")or contains(@class,"time")][not(.//div)]')
  stamps=[compress(string(tt))for tt in stamps if re.search(r'(?:19|20)\d{2}',string(tt))]
  if stamps and len(stamps[0])<50:
   if p=='TI':changed=press(stamps[0])
   else:date=press(stamps[0])
 title=title or (compress(string(d.xpath('//h1')[0]))if p in {'CU','FO','AF','FR','TI','RA','SM','GT'} and d.xpath('//h1') else '') or m.get('og:title')or head
 title=compress(title)or head
 title=re.sub(r'\s*(?:\|\s*(?:GoShopShanghai|SmartShanghai|Nomfluence|Frommer|The Guardian|Travel)| - AFAR).*','',title,flags=re.I)
 title=title.replace(' – ',' – ').strip(' -')
 if n in GUIDES or n in SKIP:raise ValueError('duplicate '+n)
 out=dict(guide='G'+n.zfill(3),layer=tier,publisher=pub,kind=kind or defkind,language=lang,title=title,byline=compress(by)[:80],published=date,modified=changed,retrieved=t[:10],url=u,otherPages=' '.join(idx()[str(j)][3] for j in parts),coverage=take or 'Main recommendations',note=note,localPageKey=k)
 GUIDES[n]=out
 return out
def G(n,types,names,*,loc=None,alt=None,add='',addtypes='',**kw):
 n=str(n);o=source(n,**kw)
 names=terms(names)
 if isinstance(loc,list):loc={i+1:x for i,x in enumerate(loc)}
 both=[(s,(loc or {}).get(i+1,'')) if isinstance(s,str)else tuple(s) for i,s in enumerate(names)]
 types=types.replace(' ','')
 if len(types)==1:types*=len(both)
 if add:
  more=terms(add);both.extend((s,'')if isinstance(s,str)else tuple(s)for s in more)
  addtypes=addtypes.replace(' ','')
  if len(addtypes)==1:addtypes*=len(more)
  types+=addtypes
 assert len(types)==len(both)and not set(types)-set('ASFREE'),(n,len(types),len(both),types,list(enumerate([x[0]for x in both],1)))
 seen=set()
 doc=norm(string(article(n)))
 for i,(name,ad)in enumerate(both,1):
  s=compress(name)
  if not s:raise ValueError(n)
  child=(alt or {}).get(i,s)
  assert (s,ad) not in seen,(n,s,ad);seen.add((s,ad))
  if not norm(s)in doc and not any(norm(s)in norm(string(article(pt)))for pt in kw.get('parts',())):CHECK.append((n,i,s))
  LEADS.append(dict(mention=o['guide']+'.'+str(i).zfill(2),guide=o['guide'],layer=o['layer'],publisher=o['publisher'],sourceName=s,searchName=child,detail=compress(ad),topic=types[i-1]))
 if o['layer']=='Guide':assert len(seen)>=3,(n,'under 3')
 o['stops']=len(seen)
def M(n,cat,x,*,r='',omit='',swap=None,display=False,**kw):
 # optional indices are one-based, prior to excluding other text
 els=article(n).xpath(x) if type(x)==str else x
 els=[compress(string(el))if not isinstance(el,str)else compress(el)for el in els]
 if r:els=[els[int(i)-1]for i in ids(r)]
 drop={int(i)for i in ids(omit)}if omit else {}
 els=[(swap or {}).get(i,el)for i,el in enumerate(els,1) if i not in drop and el]
 if display:print(n,' / '.join(els));return
 G(n,cat,els,**kw)
def omit(s,why):
 for i in idlist(s):
  assert i not in SKIP and i not in GUIDES,(i,'duplicate')
  SKIP[i]=why
def tocsv(f,rows):
 if not rows:return
 with (home/f).open('w',encoding='utf-8-sig',newline='')as out:
  c=csv.DictWriter(out,fieldnames=list(rows[0]))
  c.writeheader()
  for row in rows:
   c.writerow({k:("'"+v if type(v)==str and v.startswith(('=','-','+','@'))else v)for k,v in row.items()})
def run(files=None):
 for fname in files or sorted((home/'curate').glob('*.py')):
  exec(compile(fname.read_text(),str(fname),'exec'),globals())
def saveout():
 gs=sorted(GUIDES.values(),key=lambda o:int(o['guide'][1:]))
 direct=[o for o in gs if o['layer']=='Guide']
 print('Guides',len(direct),'mentions',sum(o['stops']for o in direct),'publishers',len({o['publisher']for o in direct}),'languages',dict(Counter(o['language']for o in direct)),'reference lists',len(gs)-len(direct),'not included',len(SKIP))
 print('Subject',dict(Counter(v['topic']for v in LEADS if v['layer']=='Guide')),'Names with edits',len(CHECK))
 tocsv('work/guides.csv',gs)
 tocsv('work/mentions.csv',sorted(LEADS,key=lambda v:v['mention']))
 save('work/wording.tsv',CHECK)
 save('work/exclude.tsv',[[k,v]for k,v in SKIP.items()])
if __name__=='__main__':run();saveout()

