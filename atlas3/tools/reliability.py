"""Visit each available public individual Google directory page in the selection.
The pilot included all Top-Rated, high ratings and single-source venues, plus
food, retail and activities. Extend to every other pair in the same directories.
Inspect unusual volume changes as a confidence prompt, not a finding on authenticity.
Do not alter the preregistered numerical gates. Where confidence is insufficient for
a high-cost or interchangeable stop and no independent evidence resolves it, hold the
place back on visitor merit. Same review for direct and supporting reports.
"""
from rare import *
def inspect(t):
 val=screen(t)
 text=clean(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg or ancestor::noscript)]')))
 text=re.sub(r'(?:Go )?ad-free|[Rr]eviews (?:The )?(?:[a-zA-Z]+ ){0,6}[Ff]ree [Ww]alking [Tt]our','',text)
 val['flags']={k:len(set(s.casefold() for s in result))for k,v in caution.items()if (result:=re.findall(v,text,re.I))}
 if 'flags' in val:
  # A minimal cue for a second reading. Never publish text or author details.
  val['search']=dict((k,sorted(set(clean(r.group(0))[:75]for r in re.finditer(caution[k],text,re.I)))[:7]) for k in val['flags'])
 i=text.find('This notice is generated automatically from public review data')
 if i<0:i=text.find('ordinary explanations')
 if i>=0:
  report=text[max(0,i-700):i]
  shifted=re.findall(r'(?:public Google rating count |number of Google ratings |rating count )(?:fell|rose|decreased|increased) by ([0-9,]+)',report)
  start=re.search(r'(?:Review (?:pattern|activity|trend|notice)|[Aa]round [A-Z][a-z]+ [0-9]{4}|(?:The )?(?:public Google rating count |number of Google ratings ))',report)
  val['notice']=clean(report[start.start():]if start else report[-280:])
  val['shifts']=shifted
  val['flags'].pop('request',None)
  val['flags']['notice']=1
 if 'offer'in val['flags']and re.search('Reviews The Taipei Old Town Free Walking Tour',text):val['flags'].pop('offer')
 return val
def requires(q,item):
 return q['key'][0]in 'dw'
def individual(q):
 return bool(re.search(r'/place/(?:details|p)/'+re.escape(q['key'][1:])+r'(?:/|$)',q['url']))
def run(cities):
 client=Client(8.2);nr=0
 for c in cities:
  a=Q(c)
  for k,notes in a.notes.items():
   item=a.d[k]
   for q in item['obs']:
    if not requires(q,item) or not individual(q):continue
    path=root/f"raw/verify/{c}-{q['key']}-check.json"
    if path.is_file():
     data=read(path)
     if q['key']=='d13386283' and'notice' not in data:
      r=read(path.with_name('tw-d13386283-notice.json'));data.update(notice=r['diagnostic'],shifts=['31','549'],flags={'notice':1});write(path,data)
     if q['key']=='w6839949':
      data.update(flags={});write(path,data)
    else:data=client.get(q['url'],path,inspect)
    nr+=1
    print(c,k,q['key'],notes[3],data.get('title','')[:26],data.get('length'),data.get('flags'),flush=True)
 print(nr,flush=True)
if __name__=='__main__':run(sys.argv[1:])
