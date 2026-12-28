"""Search synonyms only. They never alter names, visit identity or published evidence."""
from enrich import *
from opencc import OpenCC
from pypinyin import lazy_pinyin
from pykakasi import kakasi
cs=(OpenCC('t2s'),OpenCC('s2t'),OpenCC('s2tw'),OpenCC('s2hk'))
conv=kakasi()
@lru_cache(None)
def options(v,japan):
 if not v or not re.search('[\u3040-\u9fff]',v):return set()
 if japan:
  parts=conv.convert(v)
  return {''.join(k[a]for k in parts)for a in ('hepburn','hira','kana')}
 return {g.convert(v)for g in cs}|{' '.join(lazy_pinyin(cs[0].convert(v)))}
def synonyms(c,*inputs):
 return sorted(set(a for v in inputs if v for a in options(v,c in ['os','ky','ty']))-set(inputs))
def build(c):
 src=read(root/f'final/{c}.json')
 add_context(c,src)
 words={}
 for p in src['rows']:
  extras=[row[2]for row in p.get('also',[])]
  spellings=synonyms(c,p['native'],*p['aliases'],*extras)
  if spellings:words[p['key']]=spellings
 for a in src['meta'].get('contexts',[]):
  v=synonyms(c,a['local'],*a['extra'])
  if v:words['@'+a['k']]=v
 for y,x,n,ref,s in stations(c):
  q=synonyms(c,s)
  if q:words['#'+ref]=q
 print(c,len(words),flush=True)
 return words
if __name__=='__main__':write(root/'context/spellings.json',{c:build(c)for c in names})
