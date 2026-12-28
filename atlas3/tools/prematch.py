from reliability import *
def factual(t):
 data=inspect(t)
 s=clean(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg or ancestor::noscript)]')))
 v=' '.join(t.xpath('//meta[@name="description" or @property="og:description"]/@content'))
 print('Listing summary',v[:504],flush=True)
 terms='sitting on the floor|floor seating|tatami|on the floor|on mats|座敷|畳|monjayaki|mentaiko|mochi|明太子|もち|squid|scallop|seafood|karaage|soy meat|soy chicken|hand-roll|hand roll|tuna rib|tuna backbone|tuna spine|assorted tuna|tuna platter|tuna sashimi|tuna cuts|shredded tuna|chateaubriand|filet sandwich|katsu sando|rice bowl|ぎょうざ|唐揚げ|中落ち|盛り合わせ|焼肉|ヒレカツ|ブリカツ|シャトー'
 data['features']=dict(Counter(k.casefold()for k in re.findall(terms,s,re.I)))
 return data
def runkeys(c,ks):
 a=Q(c,'pool');cl=Client(9.75)
 for k in ks:
  o=next(o for o in a.d[k]['obs']if k==o['key'])
  assert individual(o)
  path=root/f"raw/verify/{c}-{k}-check.json"
  data=cl.get(o['url'],path,factual)
  print(k,data.get('card'),data.get('features'),data.get('flags'),flush=True)
if __name__=='__main__':runkeys(sys.argv[1],sys.argv[2:])
