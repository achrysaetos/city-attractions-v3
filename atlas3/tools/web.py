from model import *
from tools.enrich import add_context
import base64,html
LAY=['land','park','water','river','rail','major','main','mid','small','district','street']
SOURCES={'c':'Ctrip','g':'Google','t':'Tripadvisor','j':'Jalan','q':'Qunar','kl':'Klook','kk':'KKday','gy':'GetYourGuide'}
def blob(f):return base64.b64encode(Path(f).read_bytes()).decode('ascii')
def inline(data):
 return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
def generate(datasets,filename,extras=None):
 ui=root/'ui'
 def asset(x):return (ui/x).read_text()
 cities={}
 aliasfile=root/'context/spellings.json'
 spellings=read(aliasfile)if aliasfile.exists()else{}
 for c in names:
  if datasets in names and c!=datasets:continue
  actual=datasets in names or datasets in ('final','preview') or datasets=='mixed' and (root/'final'/f'{c}.json').exists()
  obj=read(root/('final' if actual else 'drafts' if datasets=='mixed' else datasets)/f'{c}.json')
  st=stations_plus(c)
  tiles=root/'tiles' if actual else root.parent/'atlas2/tiles'
  if actual:
   add_context(c,obj,datasets=='final' or datasets=='release')
   path=root/'builds/proofs'/f'{c}.stats.json'
   stats=extras[c]['stats'] if extras is not None else read(path)['stats'] if path.exists() else {}
   if datasets=='final':assert stats and stats.get('seen')is not None,(c,'missing recheck data')
   for p in obj['rows']:
    if p['key']in stats.get('reversals',{}):
     p['alternative']=stats['reversals'][p['key']]
  cities[c]=dict(words=spellings.get(c,{}),meta=obj['meta'],rows=obj['rows'],stations=st,labels=read(tiles/(c+'.labels')),roads=read(tiles/(c+'.roads')),geo=blob(tiles/(c+'.bin')))
 data=inline(dict(cities=cities,groups=CATS,grades=GRADES,sources=SOURCES,layers=LAY,policy=P,descriptions=STUDY))
 base=asset('base.html');css=asset('style.css')
 for key in ('dmsans','newsreader'):
  css=css.replace('__'+key.upper()+'__',blob('fonts/'+key+'.ttf'))
  base=base.replace('__'+key.upper()+'_LICENSE__',html.escape(Path('fonts/'+key+'.txt').read_text()))
 js='\n'.join(asset(f+'.js')for f in ['core','map','guides','areas','views','rail','actions'])
 if datasets=='preview':
  base=base.replace('Nine cities, five ways to explore','Nine-city preview')
  js=js.replace('The companion audit gives the formulas and reasons for exclusions.','').replace('Each visit has to be popular,','This is a working edition. The guide comparison covers all nine cities. Checks on individual listings are continuing. Each visit has to be popular,').replace('class="contextDate">Dec 2026','class="contextDate">Preview · Dec 2026')
 if datasets in names:
  base=base.replace('Nine cities, five ways to explore',names[datasets]+' preview').replace('<nav id="citytabs"','<span class="edition">Preview</span><nav id="citytabs"')
  css+='\n#citytabs,#cityPicker{display:none!important}.edition{font-size:12px;font-weight:650;letter-spacing:.04em;color:#a83820;background:#fae6da;border-radius:6px;padding:5px 9px;margin-right:auto}@media(max-width:460px){.edition{font-size:11px;padding:4px 6px}}'
  js=js.replace('The companion audit gives the formulas and reasons for exclusions.','').replace('Each visit has to be popular,','This preview is under review. Each visit has to be popular,')
 base=base.replace('__STYLE__',css).replace('__SCRIPTS__',js).replace('__DATA__',data)
 assert not re.search(r'__(?:STYLE|DATA|SCRIPTS|DMSANS|NEWSREADER)__',base)
 out=root/filename;out.write_text(base)
 print('Built',out,len(cities),sum(len(d['rows'])for d in cities.values()),len(base.encode()),flush=True)
if __name__=='__main__':generate(sys.argv[1]if len(sys.argv)>1 else'drafts',sys.argv[2]if len(sys.argv)>2 else 'builds/demo.html')
