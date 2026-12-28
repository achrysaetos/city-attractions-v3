from lxml import html
import sys,re
def tree(k):
 return html.fromstring(open('debug/'+k,'rb').read().decode())
for k in sys.argv[1:]:
 a=tree(k)
 print('\n', k)
 print([(x.get('id') or x.get('type'),len(x.text),x.text.strip()[:70]) for x in a.xpath('//script') if x.text and len(x.text)>12000][:9])
 print(' '.join(' '.join(a.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg or ancestor::noscript)]')).split())[:900])
