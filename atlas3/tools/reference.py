"""Use a finite list of public pages of actual venues, public services and local visitor guides."""
from public import *
import hashlib
def reference(t):
 for node in t.xpath('//script|//style|//noscript|//svg|//iframe|//form|//textarea|//object'):node.drop_tree()
 title=clean(' '.join(t.xpath('//title/text()')))[:145]
 # Only page navigation and the first portion of the public visitor information are used.
 nav=[]
 for e in t.xpath('//a[@href]'):
  lbl=clean(e.text_content())
  u=e.get('href')
  if lbl and len(u)<256 and not re.match('(?:#|data:|javascript:|tel:|mailto:)',u):nav.append([lbl[:71],u])
 body=clean(' '.join(t.xpath('//body//text()')))
 return dict(title=title,summary=body[:6000],nav=nav[:130])
def cache(u):return Path('raw/references/'+hashlib.sha1(u.encode()).hexdigest()[:15]+'.json')
def run(args):
 # Visit only named HTTPS locations supplied by editors.
 l=[s for s in args if re.match(r'^https://[A-Za-z0-9.-]+\.[a-z]{2,8}/',s)]
 assert len(l)==len(args)
 cli=Client(6.2,allow={urlsplit(s).hostname for s in l})
 for u in l:
  obj=cli.get(u,cache(u),reference)
  if obj:print(u,obj['title'],len(obj['summary']),cache(u).name,flush=True)
if __name__=='__main__':run(sys.argv[1:])
