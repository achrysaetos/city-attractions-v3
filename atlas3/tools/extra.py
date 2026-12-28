from guide import *
def more(t):
 h=t.xpath('//*[@*]'); counts=Counter(n for a in h for n in a.attrib if n.startswith(('data-','v-','item'))); vals=[]
 for a in h:
  for k,v in a.attrib.items():
   if len(v)>500 and not v.startswith(('data:','M ')):vals.append([a.tag,k,len(v),v[:76]])
 body=' '.join(t.xpath('//body//text()[not(ancestor::script|ancestor::noscript|ancestor::style)]')).split()
 scripts=[v.text or''for v in t.xpath('//script') if len(v.text or'')>4000]
 urls=list(dict.fromkeys(re.findall(r'(?:(?:/eng|/content|/en|/see-do-singapore)/[a-z0-9-_/]{10,130}(?:\.html|/))',html.tostring(t,encoding='unicode'),re.I)))
 headings=[clean(z.text_content())[:80]for z in t.xpath('//*[self::h1 or self::h2 or self::h3 or self::h4 or self::strong]')][:40]
 print(counts.most_common(16),vals[:6],[(len(x),x[:50])for x in scripts][:4],flush=True)
 print('TEXT',' '.join(body)[:230],flush=True)
 other=[]
 for x in h:
  for k,v in x.attrib.items():
   if len(v)>350 and v.startswith(('[','{')):
    try:obj=json.loads(v)
    except:continue
    def labels(o):
     if type(o)==dict:
      lab={k:clean(o[k]) for k in o if re.fullmatch('url|name|id|title|link|label|alt|articleTitle|path|pagePath|articleUrl|pageTitle|headline|attractionName|destination|linkUrl|ctaLink|tagTitle|titleText|listingUrl|textTitle',k,re.I) and type(o[k])==str and len(o[k])<=180}
      if lab:other.append(lab)
      for v in o.values():labels(v)
     elif type(o)==list:
      for e in o:labels(e)
    labels(obj)
 return dict(heads=headings,links=urls[:300],others=other)
f=Client()
for c in ['sz','sg','hk']:
 x=f.get(homes[c],Path('raw/public')/(c+'.extras.json'),more)
 print(c,x.get('heads',[])[:8],x.get('links',[])[:2],len(x.get('others',[])),flush=True)
