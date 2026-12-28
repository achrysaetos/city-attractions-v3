"""Generate the self-contained decision browser and coverage report."""
from pathlib import Path
import html,sys,base64,json,collections,csv,math,re
from collections import Counter,defaultdict
from statistics import median
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from common.rule import P,names,CATS,read,primary,evidence,evaluate
OUT=ROOT/'builds'
PROOF=OUT/'proofs'
REGR=ROOT/'release_guides/data'
def csvfile(src):
 with open(src,encoding='utf-8-sig',newline='')as f:
  yield from csv.DictReader(f)
def table(n):return csvfile(PROOF/(n+'.csv'))
def clear(s):
 return s[1:] if re.match(r"^'\s*[=+@-]",s)else s
def inline(o):return json.dumps(o,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('\u2028','\\u2028').replace('\u2029','\\u2029')
def fmt(a):return format(a,',') if type(a)==int else str(a)
def esc(a):return html.escape(fmt(a))
s=read(PROOF/'guide-data.json')
cities=s['cities']
sc={c:read(PROOF/(c+'.stats.json'))for c in names}
summ={c:v['total']for c,v in sc.items()}
dset=s['places']
current=[x for x in dset if x['z']]
code=lambda p:p['c']+'-'+p['k']
byid={code(x):x for x in dset}
N=len(current)
ct=lambda k:sum(z[k]for z in summ.values())
campaign=Counter(x['d']for x in dset if x['z']or x['b'])
def page_url(x):return x if re.match('^https?://',x)else ''
cats={**CATS,'X':'Other'}
cat_rev={v:k for k,v in cats.items()}
STATES=['Selected','Visitor test','Below threshold','Unverified pin','Out of scope','Other guide lead']
def access():
 data=defaultdict(list);sources=[]
 for r in table('Evidence/All-listings'):
  if r['Role']!='Used': continue
  n=r['Source']
  if n not in sources:sources.append(n)
  u=page_url(r['Rating page'])or page_url(r['Listing URL'])
  data[r['Candidate ID']].append([sources.index(n),float(r['Stars']),int(r['Count']),u,r['Rounded']=='Yes',r['Access date'][5:],r['Source ID'][3:]])
 return data,sources
def payload():
 data,sources=access()
 records=[];catsum=Counter();views=Counter();totals=Counter();guide_ids=set()
 for r in table('Evidence/Decisions'):
  ident=r['Candidate ID'];c=ident[:2];x=byid.get(ident,{})
  ob=data[ident];ob.sort(key=lambda z:(-z[2],z[-1]))
  status=STATES.index(r['Outcome'])
  rank=int(r['Published rank']or 0)
  assert ob and len(ob)==int(r['Platform count'])
  assert ob[0][1]==float(r['Lead stars'])and ob[0][2]==int(r['Lead count']),(ident,r['Lead stars'],ob[0])
  assert bool(rank)==bool(x.get('z')) and (not rank or x['i']==rank),ident
  if x:guide_ids.add(ident)
  key=cat_rev[r['Category']]
  flag=0
  for bit,test in enumerate(('Failing after one 0.1 star drop','Failing after omitting one source','Spread at least 0.4','20 percent less volume risk','One 0.1 star rise could qualify','25 percent more volume could qualify','Passes if one source removed','Would meet numerical thresholds if located','Veto source IDs','Source that qualifies alone')):
   if r[test] not in ('','No'):flag|=1<<bit
  if flag&16:totals['up']+=1
  if flag&32:totals['more']+=1
  if flag&64:totals['omit']+=1
  if flag&256 and status==2:totals['veto']+=1
  if flag&128:totals['pin']+=1
  if status==2 and flag&(16|32):totals['near']+=1
  if status==0 and flag&1:totals['sensitive']+=1
  if status==0 and flag&12==12:totals['bothrisk']+=1
  if status==0 and r['Supporting platforms']and int(r['Supporting platforms'])>=2 and flag&7==0:flag|=1024
  nm=clear(r['Place']);display=x.get('n')or nm
  local=clear(r['Local name'])
  aliases=list(dict.fromkeys([nm,local,x.get('l',''),*clear(r['Listed names']).split(' | ')]))
  aliases=[a for a in aliases if a and a not in (display,'-')]
  why=clear(r['Explanation']);note=x.get('r','')
  if why==note or why in note:why=note or why;note=''
  if note and status!=0 and note in why:note=''
  if status!=0 and note and r['Basis']=='Rule' and ('All four' in note or 'rating' in note.lower() or 'cutoff' in note):why=note;note=''
  views[status]+=1;catsum[key]+=1
  records.append([ident,display,key,status,rank,r['District'],aliases,why,ob,r['All qualifying paths'],flag,len(x.get('f',[])),note,r['Priority'],x.get('d',''),float(r['Combined stars']) if r['Combined stars'] and key!='X'else None])
 extra=[]
 for k,x in byid.items():
  if k in guide_ids:continue
  assert not x['z']and not x.get('v'),(k,x['n'],x['d'])
  extra.append([k,x['n'],x['g'],5,0,x.get('a',''),[x['l']]if x['l']else [],x['r'],[],'',0,len(x['f']),'','',x['d'],None])
 views[5]=len(extra)
 assert views[0]==N==ct('count') and views[1]==ct('declined') and views[2]==ct('below')
 assert totals['sensitive']==ct('tick')and totals['pin']==ct('qualifiedUnlocated')
 assert sum(bool(r[10]&1024)for r in records)==ct('highestSupport')
 totals.update(records=len(records),names=len(extra))
 print('decisions',views,'tests',totals)
 return dict(cities=names,cats=cats,sources=sources,rows=records+extra,policy=P),totals
def num(v):
 if isinstance(v,tuple):return v[0]
 return v
def show(v):
 if isinstance(v,tuple):return v[1]
 return esc(v)
def linked(c,name=None):return (0,'<button class="link" data-c="'+c+'">'+esc(name or names[c])+'</button>')
def entry(c,k):return '<button class="link" data-k="'+c+'-'+k+'">'+esc(byid[c+'-'+k]['n'])+'</button>'
def tab(head,body,total=True,label='',tip=''):
 headers=''.join('<th scope="col">'+esc(h)+'</th>'for h in head)
 def line(row):
  return '<tr><th scope="row">'+show(row[0])+'</th>'+''.join('<td>'+show(x)+'</td>'for x in row[1:])+'</tr>'
 assert all(len(r)==len(head)for r in body),body[0]
 rows=''.join(line(r)for r in body)
 out='<div class="scroll" tabindex="0" role="region" aria-label="'+esc(label)+'"><table aria-label="'+esc(label)+'"><thead><tr>'+headers+'</tr></thead><tbody>'+rows+'</tbody>'
 if total:
  nums=[sum(num(v) for v in col) if all(type(num(v))==int for v in col)else '—'for col in list(zip(*body))[1:]]
  out+='<tfoot>'+line(['Total']+nums)+'</tfoot>'
 return out+'</table></div>'+('<p class="quiet">'+esc(tip)+'</p>' if tip else '')
def sel_table():
 return tab(['City','Places',*CATS.values(),'Signature','Outings','Area notes'],
 [[linked(c),v['count'],*[r['count']for r in sc[c]['category']],v['signature'],v['outings'],sum(1 for q in (ROOT/'context'/f'{c}.tsv').read_text().splitlines()if q.strip())]for c,v in summ.items()],
 label='Ranked visits and unranked notes by city',tip='Choose a city to inspect individual decisions. Signature visits are included in Places. Each outing links several visits. Extra area notes have no separate rank.')
def match_table():
 body=[]
 for c,v in cities.items():
  start,found,full,now,both,multi,beyond,fresh=v['stats']
  assert now==summ[c]['count']
  body.append([linked(c),v['n'],str(len(v['pub'])),now,now-both,both,multi,beyond,fresh])
 return tab(['City','Guide articles','Families','Places','Ratings only','Both','2+ families','Beyond top 2','Recent'],body,label='Direct guide overlap and source dependence',
 tip='Only Ratings only and Both add up to Places. The last three columns overlap. Beyond top 2 counts visits with a match outside that city’s two most frequent publisher families. Recent means a dated guide from 2024–26. A publisher may cover several cities.')
def delta_table():
 body=[]
 for c,v in cities.items():
  q=Counter(x['d']for x in dset if x['c']==c)
  body.append([linked(c),v['stats'][0],q['Guide discovery'],q['Guide reconsideration'],q['Joint reconsideration'],q['Independent check'],q['Removed'],v['stats'][3]])
 return tab(['City','First list','Discovered','Revisited','Joint','Other checks','Removed','Final'],body,label='Changes after the fixed first list')
def funnel():
 return tab(['City','B','Located','Below cut','Passed','Declined','Ranked','Pin unclear¹'],
 [[linked(c),str(v['b']),v['located'],v['below'],v['eligible'],v['declined'],v['count'],v['qualifiedUnlocated']]for c,v in summ.items()],label='Screening by city',
 tip='B is the reference review count for the city. ¹ The last column sits outside Located. These records clear the numerical test but lack a verified location for this precise visit. Some cover providers whose individual activities have separate entries.')
def sens():
 return tab(['City','Places','1 platform','Spread ≥0.4','Loses at −0.1','Loses at −20%','Holds if 1 lost','Strongest','Rank ±10¹'],
 [[linked(c),v['count'],v['single'],v['split'],v['tick'],v['smaller'],v['stable'],v['highestSupport'],v['rankSwing']]for c,v in summ.items()],label='Sensitivity of admitted places',
 tip='These tests overlap. ¹ The last column counts places moving ten or more positions between the two trial weights. It measures how much the order changes, with the same places still included.')
def cat_table():
 body=[]
 for i,(g,title)in enumerate(CATS.items()):
  def total(label):return sum(next(v for v in data['category']if v['g']==g)[label]for data in sc.values())
  picks=[x for x in current if x['g']==g]
  body.append([(0,'<button class="link" data-g="'+g+'">'+esc(title)+'</button>'),total('located'),total('eligible'),total('count'),sum(not x['f'] for x in picks),sum(bool(x['f']) for x in picks),total('tick'),total('single')])
 return tab(['Category','Located','Passed','Ranked','Ratings only','Both','Loses at −0.1','1 platform'],body,label='Selections, guides and rating sensitivity by category')
def paths():
 rows=[]
 for g,v in P['bands'].items():
  for p,(a,scale,lead,q)in v.items():
   rows.append([cats[g],p,a,'× '+str(scale),f'{lead:.1f}',f'{q:.2f}',f'{P["agreement"][g]:.1f}' if p=='Agreement'else '—'])
 return tab(['Category','Path','Absolute min','B factor','Lead ★','Combined ★','Each of 2 ★'],rows,False,label='Minimum thresholds for all four admission paths')
def material():
 data,tests=payload()
 def guide(i):return sum(z['stats'][i]for z in cities.values())
 val=dict(**tests,n=N,sign=ct('signature'),declined=ct('declined'),located=ct('located'),eligible=ct('eligible'),single=ct('single'),spread=ct('split'),robust=ct('stable'),strict=ct('highestSupport'),less=ct('smaller'),rounded=ct('rounded'),tiny=ct('tiny'),swing=ct('rankSwing'),paths_std=sum(a['path']['Standard']for a in summ.values()),
  initial=guide(0),reg=guide(1),withtext=guide(2),text=guide(2)-guide(1),both=guide(4),solo=N-guide(4),mult=guide(5),beyond=guide(6),recent=guide(7),
  guides=sum(a['n']for a in cities.values()),mentions=sum(a['mentions']for a in cities.values()),samples=sum(a['sample']for a in cities.values()),added=N-campaign['Kept'],removed=campaign['Removed'],discover=campaign['Guide discovery'],reconsider=campaign['Guide reconsideration'],joint=campaign['Joint reconsideration'],independent=campaign['Independent check'],responses=ct('sources'),outings=ct('outings'),leads=ct('leads'),newp=ct('newKeys'),fresh=ct('passFromExtra'),prior=sum(1 for x in table('Checks/Previous-edition')))
 val.update(bothshare=f"{val['both']/N:.1%}",sigshare=f"{ct('signature')/N:.0%}",walknote=sum(1 for r in table('Area-notes')))
 val['ratingrecords']=sum(1 for r in table('Evidence/All-listings')if r['Role']=='Used')
 val['without']=val['records']-val['located']
 val['held']=sum(1 for x in dset if not x['z']and len(x['f'])>=2)
 val['guidechange']=val['discover']+val['reconsider']+val['joint']
 val['unrated']=sum(not bool(x['t']) for x in current)
 val['digits']=sum(a['medianN']>0 for a in summ.values())
 val['most']=sum(1 for x in current if x['f'] and (len(x['f'])==1))
 val['total_area']=sum(x['g']=='A'for x in current)
 val['allbands']=sum(a['path'].get('Wide',0)for a in summ.values())
 val['familysum']=sum(len(a['pub'])for a in cities.values())
 val['survive']=N-val['sensitive']
 val['vulnerable']=val['sensitive']
 val['share']=f"{val['eligible']/val['located']:.1%}"
 val['rate']=f"{N/val['eligible']:.1%}"
 val['passshare']=f"{N/val['located']:.1%}"
 val['dates']='26–28 December 2026'
 val['ratingdates']='–'.join(str(q)for q in (min(min(v['dates']) for v in sc.values()),max(max(v['dates'])for v in sc.values())))
 obj={k:esc(v)for k,v in val.items()}
 for k,v in {'selected':sel_table(),'overlap':match_table(),'delta':delta_table(),'funnel':funnel(),'sensitivity':sens(),'categories':cat_table(),'paths':paths()}.items():obj[k]=v
 for face in ('dmsans','newsreader'):
  font=ROOT.parent/'atlas2/fonts'/face
  obj[face]=base64.b64encode(font.with_suffix('.ttf').read_bytes()).decode()
  obj[face+'_lic']=html.escape(font.with_suffix('.txt').read_text())
 from tools.audit_details import features as augment
 obj.update(augment(table,csvfile,REGR,tab,sc,cities))
 from tools.consensus import assess
 extra=assess(data,table,csvfile,REGR,tab,linked)
 print('consensus',str({k:v for k,v in extra.items() if k!='repeats'}))
 obj.update({k:fmt(v) for k,v in extra.items()})
 obj['names']=fmt(tests['names']+extra['extra'])
 doc=(ROOT/'ui/audit.html').read_text()
 doc=re.sub(r'\{\{([a-z_]+)\}\}',lambda m:obj[m[1]],doc)
 doc=re.sub(r'\[\[([a-z]{2})-([\w]+)\]\]',lambda m:entry(m[1],m[2]),doc)
 assert not re.search(r'\{\{[a-z_]+\}\}|\[\[[a-z]{2}-\w+\]\]',doc)
 doc=doc.replace('__AUDIT_JS__',(ROOT/'ui/audit.js').read_text()).replace('__AUDIT_CSS__',(ROOT/'ui/audit.css').read_text()).replace('__AUDIT_DATA__',inline(data))
 (OUT/'Coverage.html').write_text(doc)
 print('Built',len(doc.encode()),val['both'],val['n'],val['initial'],val['guides'],val['ratingdates'],val['responses'])
if __name__=='__main__':material()
