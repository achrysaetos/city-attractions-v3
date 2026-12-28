"""Locate references to the eight assigned programs in local public-source extracts."""
from pathlib import Path
import sys,re,gzip,html,json
import urllib.parse as ul
base=Path(__file__).parent
root=base.parents[1]
ids='34077231 34300803 31386253 34406202 27532084 34045272 25808501 34327213'.split()
pat=re.compile('|'.join(ids)+r"|musubu|むすぶ寿司|寿司体験.{0,20}結|鮨体験.{0,20}結|結び寿司|Japanese[\W_]*crafts?[\W_]*workshop|kawaii[\W_]*osaka|かわいい大阪|bac[\W_]*osaka|ninja[\W_]*sanctuary|忍者サンクチュアリ|sora[\W_]*kyoto|kyoto[\W_]*samurai[\W_]*walk|cooking.class.{1,8}walking.tour|sekisaku|関作ビル|大久保.{0,10}2[―−ー–-]5[―−ー–-]22|道玄坂.{0,2}1[―−ー–-]10[―−ー–-]8|Dogenzaka.{1,4}1-10-8",re.I)
def harvest():
 for leaf in ['raw','independent/japan','independent/jpaccess','guides','japan','local_evidence','common/geo','../atlas2/raw','archive','pool','candidate']:
  for p in sorted((root/leaf).rglob('*')):
   if not p.is_file() or p.suffix in ['.pyc','.pdf','.py','.mjs','.woff','.ttf','.pbf'] or p.stat().st_size>60_000_000:continue
   if leaf in ['archive','candidate','pool','common/geo'] and not re.match('os|ty|ky|kn',p.name):continue
   try:s=(gzip.open(p,'rt').read() if p.suffix=='.gz' else p.read_text())
   except Exception:continue
   if not re.search(r'(?i)34077231|34300803|31386253|34406202|27532084|34045272|25808501|34327213|musubu|sushi|craft|kawaii|bac|ninja|sora|samurai|cooking|sekisaku|dogenzaka|寿司|鮨|かわいい|忍者|大久保|関作ビル|道玄坂',s):continue
   s=s.replace('–','-').replace('\t',' ')
   if p.suffix=='.gz':
    s=html.unescape(s)
   done=set()
   for m in pat.finditer(s):
    word=m.group().lower()
    if len(word)>48 or word in done:continue
    done.add(word)
    print(p.relative_to(root),m.start(),word,re.sub(' +',' ',s[max(m.start()-80,0):m.end()+130].replace('\n',' ')),sep='\t')
if __name__=='__main__':harvest()
