from public import *
def fact(t):
 def attrs(q):return [(a.get('property'),a.get('content'))for a in t.xpath('//head/meta[@content and @property]')if re.match(q,a.get('property'))]
 out={'title':clean(' '.join(t.xpath('//title/text()'))),'metadata':attrs('og:title|place:location|business:contact|geo:|og:locality|og:street') }
 out['related']=links(t,'/AttractionProductReview|/Tourism-|/ToursAndTickets|/Tourism_Globe')[:60]
 texts=[clean(''.join(q.itertext()))for q in t.xpath('//h1|//h2|//h3|//h4|//button|//address|//h5')]
 out['headings']=list(dict.fromkeys(v for v in texts if v and len(v)<124))[:85]
 out['tables']=[]
 for section in t.xpath('//script[@type="application/ld+json"]/text()'):
  try:
   for v in (lambda a: a if type(a)==list else [a])(json.loads(section)):
    out['tables'].append({f:v[f]for f in ('name','@type','url','address','geo','aggregateRating')if f in v})
  except ValueError:pass
 return out
if __name__=='__main__':
 a=Client(6)
 for token in sys.argv[1:]:
  c,k=token.split('-')
  x=next(o for r in read('checks/preview/'+c+'.json')for o in r['obs'] if o['key']==k)
  info=a.get(x['url'],'raw/tacheck/'+token+'.json',fact)
  print(str(info)[:2200])
