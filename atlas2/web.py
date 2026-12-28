from v2 import *
from local_context import extra as other_rating
from mapper import LAY
import sys,base64,html
from zipfile import ZipFile,ZIP_DEFLATED
def encodefile(filename):
 return base64.b64encode(Path(filename).read_bytes()).decode('ascii')
def read(name):
 return Path('app/'+name).read_text()
def inline(data):
 return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
def webplace(p):
 d={k:v for k,v in p.items() if k in 'key rank cr group name native area note pick rating reviews rounded shown score addr lat lon station pinnote site placeid different support why test reason avg adj bonus confirmation b verified second broad level minavg cut stable loss roundrisk robust small_dissent small_flip tick'.split() and v is not None and v!=''}
 other=other_rating(p['city'],p['key'])
 if other:d['tabelog']=other
 d['proof']=[{k:o[k] for k in 'key type rating reviews shown rounded url modified date listing'.split() if k!='modified' or o.get(k)} for o in p['sources']]
 if p.get('anchor') and p['anchor'].startswith('https://www.openstreetmap.org/'):d['osm']=p['anchor']
 if p.get('anchor') and p['anchor'].startswith('https://msearch.gsi.go.jp/'):d['pinSource']=p['anchor']
 if p['origin']!=p['name'] and p['origin']!=p['native']:d['alias']=p['origin'][:90]
 return d
def genpage(codes,filename):
 data={}
 for c in codes:
  meta=load('release/'+c+'_meta.json')
  pool=load('release/'+c+'_pool.json')
  meta['keep']=pool['keep']
  rows=load('release/'+c+'_final.json')
  meta['stamp']=min(r['date'] for r in rows)
  converted=[]
  for p in rows:
   d=webplace(p)
   d['positions']=pool['positions'][p['key']]
   if c in CN:
    d['am']=p['amap'].split('position=')[-1].split('&')[0]
   converted.append(d)
  st=[s+[which_area(c,*s[:2])[0]]for s in station_records(c)]
  data[c]=dict(meta=meta,rows=converted,stations=st,labels=load('tiles/'+c+'.labels'),roads=load('tiles/'+c+'.roads'),geo=encodefile('tiles/'+c+'.bin'))
 obj=inline(dict(cities=data,groups=CATEGORIES,sources=SOURCES,layers=LAY,tests=TESTS))
 base=read('base.html')
 css=read('style.css')
 for key in ('dmsans','newsreader'):
  css=css.replace('__'+key.upper()+'__',encodefile('fonts/'+key+'.ttf'))
  base=base.replace('__'+key.upper()+'_LICENSE__',html.escape(Path('fonts/'+key+'.txt').read_text()))
 base=base.replace('__STYLE__',css)
 js='\n'.join([read(f+'.js') for f in ['core','map','views','rail','actions']])
 base=base.replace('__SCRIPTS__',js).replace('__DATA__',obj)
 assert not re.search(r'__(?:STYLE|DATA|SCRIPTS|DMSANS|NEWSREADER)__',base)
 Path(filename).write_text(base)
 print('Built',filename,len(data),len(base.encode()),flush=True)
if __name__=='__main__':
 codes=sys.argv[1:-1] or list(CITIES)
 genpage(codes,sys.argv[-1])
