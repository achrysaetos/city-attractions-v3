from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools import subset
import logging,time,json,hashlib
logging.getLogger('fontTools').setLevel(logging.ERROR)
work=Path('tmp/pdfs');work.mkdir(parents=True,exist_ok=True)
def typeface(alias,fam,wt,opsz=None,characters=''):
 code=alias+('-'+hashlib.sha256(characters.encode()).hexdigest()[:9] if characters else '')
 p=work/(code+'.ttf')
 if p.exists():return str(p)
 f=TTFont('fonts/'+fam+'.ttf')
 if characters:
  opt=subset.Options();opt.layout_features=[];opt.hinting=False
  sub=subset.Subsetter(options=opt);sub.populate(text=characters);sub.subset(f)
 args={'wght':wt}
 if opsz:args['opsz']=opsz
 instantiateVariableFont(f,args,inplace=True,optimize=True)
 # Separate internal font names prevent PDF viewers merging different weights.
 for nid,cont in [(1,alias),(2,'Regular'),(3,'Atlas Guide '+alias),(4,alias),(6,alias)]:
  for rec in list(f['name'].names):
   if rec.nameID==nid:f['name'].removeNames(nid,rec.platformID,rec.platEncID,rec.langID)
  f['name'].setName(cont,nid,3,1,1033)
 f.save(p)
 print('made',alias,p.stat().st_size,flush=True)
 return str(p)
def prepare(cities):
 fonts={}
 for k,wt in (('Regular',430),('Semibold',610),('Bold',740)):
  fonts['Ink'+k]=typeface('Ink'+k,'dmsans',wt,13)
 fonts['Book']=typeface('Book','newsreader',530,20)
 fonts['Title']=typeface('Title','newsreader',530,43)
 chars={'jp':'','sc':'','tc':''}
 for c in cities:
  l=language(c)
  m=json.load(open('release/'+c+'_meta.json'))
  s={k for r in m['routes'] for k in r['ids']}
  data=[p for p in json.load(open('release/'+c+'_final.json')) if p['pick'] or p['key'] in s]
  text=json.dumps([data,m['local'],['新加坡','臺北市']],ensure_ascii=False)
  chars[l]+=text
 for k,v in chars.items():
  alias='Local'+k.upper()
  if v:fonts[alias]=typeface(alias,'notosans'+k,460,None,''.join(sorted(set(v+' ··'))))
 return fonts
def language(c):return 'jp' if c in ('ty','ky','os') else 'tc' if c in ('hk','tw') else 'sc'
if __name__=='__main__':prepare(['sh','ty','ky','os','sz','bj','hk','sg'])

