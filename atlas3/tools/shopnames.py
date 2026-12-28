from shopsample import *
from urllib.parse import urljoin
def nexts():
 d={}
 for c,indices in [('sh',[44]),('sz',[33,40]),('bj',[23,27])]:
  o=read(f'raw/public/{c}.retail.json')
  for i in indices:d[f'{c}-{i}']=urljoin(o['source'],o['guide'][i][2])
 return d
def sample(t):
 top=t.xpath('//*[@id="main_content" or @id="article" or @id="content" or @id="body" or @class="article" or @class="story"]')
 words=top or t.xpath('//body')
 seg=clean(' '.join(words[0].xpath('.//text()[not(ancestor::script|ancestor::style|ancestor::noscript|ancestor::nav)]')))
 entities=re.findall(r'\b(?:[A-Z0-9][a-zA-Z0-9\-()\.&\'’ー]+(?: (?:in|on|to|and|no|of|for|the))? ){0,5}[A-Z0-9][a-zA-Z0-9\-&()\.\'’ー]+',seg)
 uniq=list(dict.fromkeys(entities))
 first=seg.find('Shopping Guide')
 if first==-1:first=0
 return dict(terms=uniq[:250],extract=seg[first:first+4800])
def fetch():
 readpages(nexts())
 f=Client(6.4)
 for c in 'ty ky os'.split():
  obj=f.get(shop[c],f'raw/public/{c}.entities.json',sample)
  print(c,len(obj.get('terms',[])),flush=True)
if __name__=='__main__':fetch()
