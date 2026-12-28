"""Activity corroboration only. Never add ticket statistics or reviews to the admitted evidence."""
from reference import *
def details(t):
 for node in t.xpath('//script|//style|//noscript|//svg|//iframe|//form|//textarea|//object|//nav|//header|//footer|//*[contains(@class,"review-") or contains(@class,"ReviewCard")]'):
  if node.getparent()is not None:node.drop_tree()
 title=clean(' '.join(t.xpath('//h1//text()')))[:120]
 s=clean(' '.join(t.xpath('//body//text()')))
 start=s.find('Overview');end=s.find('Reviews (',start+1)
 if start<0:start=s.find('Meeting and Pickup')
 if start<0:start=s.find('What To Expect')
 if end<0:end=s.find('Helpful',start)
 if end<0:end=len(s)
 s=s[start:min(start+6300,end)]
 return dict(name=title,frompage=re.split(r'(?i)Based on .{0,35}reviews|Reviews .{0,24} Total reviews|Why travelers loved this|verified reviews|Read reviews',s)[0])
def run(args,live):
 c=Client(8,allow=['www.viator.com'])
 for x in args:
  page=Path('raw/program/site-'+x+'.json')
  if not page.exists()and live:
   link=read(Path('raw/references/'+x+'.json'))['url']
   if not link.startswith('https://www.viator.com/tours/'):raise ValueError(link)
   data=c.get(link,page,details)
   if c.blocks:break
  if page.exists():
   p=read(page);print(p['name'],len(p['frompage']))
   print(p['frompage'][:6000])
if __name__=='__main__':run([a for a in sys.argv[1:]if not a.startswith('--')],'--fetch'in sys.argv)
