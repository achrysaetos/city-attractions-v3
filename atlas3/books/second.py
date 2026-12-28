"""Look for omissions in the sealed article sample without changing it.
Very common and very short terms are intentionally skipped. Unchecked hits can be
footers, transit, old branches, addresses or incidental names, never new votes.
"""
from reconcile import *
from lxml import html
import gzip
import time
def page(b,i):
 g=b.guides[i];p=b.home/'downloads'/(g['localPageKey']+'.html.gz')
 return html.fromstring(gzip.open(p,'rt',encoding='utf8').read())
def content(d):
 v=lambda z:' '.join(z.text_content().split())
 for e in d.xpath('//*[contains(@class,"ugc_article_section")]|//script|//style|//noscript|//form[not(.//article)]|//nav[not(.//article)]|//aside[not(.//article)]|//footer[not(.//article)]|//header[not(ancestor::article) and not(.//article)]|//*[contains(@class,"related-posts") or contains(@class,"comments-area")]'):e.drop_tree()
 a=d.xpath('//article|//main|//*[@itemprop="articleBody"]|//*[contains(@class,"entry-content") or contains(@class,"ut-detail-content") or contains(@class,"article--text") or @id="cmsPage" or @id="content"]')
 m=max(a,key=lambda z:len(v(z)))if a else d
 if m!=d and len(v(m))<min(1250,.32*len(v(d))):m=d
 return ' '.join(s.strip() for s in m.itertext() if s.strip())
def extract(b):
 dest=b.path/'text'
 dest.mkdir(exist_ok=True)
 texts={}
 for i in sorted(b.real):
  p=dest/(i+'.txt')
  if not p.is_file():p.write_text(content(page(b,i)))
  texts[i]=p.read_text()
 return texts
def terms(b,x):
 k=x['key'];a=b.pool[k]
 seq=set([x['name'],x.get('native')or'',*(x.get('aliases')or[]),a['name'],a['native'] or '',*a['alt']])
 for v in list(seq):
  if not v:continue
  n=re.split(r' (?:(?:@|at|in|on|by) |[–/—\-] )|[（(]',v)[0]
  if len(n)>=5:seq.add(n)
  if n.lower().endswith(' singapore'):seq.add(n[:-10].strip())
 seq.update((v.strip()for z in rows(b.path/'search.tsv')if z[0]==k for v in z[1:]))
 return {norm(q)for q in seq if q and len(norm(q))>=(3 if re.search('[\u3040-\u9fff]',q)else 5)}
def score(b,topics=None):
 texts=extract(b);z={i:norm(s)for i,s in texts.items()};out=defaultdict(list)
 for k,x in b.picks.items():
  queries=terms(b,x)
  on=b.articles(k)
  for i,s in z.items():
   if i in on:continue
   hits=sorted([q for q in queries if q in s],key=lambda q:(-len(q),q))
   if not hits:continue
   out[k].append([i,hits[0]])
 save(b.path/'body.json',out)
 return out
def see(b,ks=None,lim=5):
 vs=js(b.path/'body.json')
 for k,row in b.picks.items():
  if ks and (b.rank(k)not in ks and k not in ks)or not ks and b.direct[k]or k not in vs:continue
  print(b.rank(k),row['name'][:22],len(vs[k]),'|'.join(short(i)+':'+s[:15]for i,s in vs[k][:lim]))
def collect(b,q):
 vs=js(b.path/'body.json')
 for ksel in q.split():
  parts=ksel.split('/');k=b.picked(parts[0]);allow={guidekey(v)for v in parts[1:]}
  print(b.rank(k),b.names[k])
  for i,v in vs.get(k,[]):
   if allow and i not in allow:continue
   doc=(b.path/'text'/(i+'.txt')).read_text()
   s=[];ix=[]
   for j,c in enumerate(doc):
    pair=norm(c)
    s.append(pair);ix.extend([j]*len(pair))
   pos=''.join(s).find(v)
   if pos<0:continue
   print(short(i),doc[max(0,ix[pos]-23):ix[pos+len(v)-1]+49])
if __name__=='__main__':
 for c in sys.argv[1:]:
  b=Review(c);score(b);see(b)
