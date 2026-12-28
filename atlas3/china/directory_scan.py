from public import *
def scan(label,us):
 p=Path('desk/'+label+'.json')
 prior=json.loads(p.read_text()) if p.exists() else {}
 retries=0
 for u in groupurls([u for u in us if u not in prior],1.95):
  try:
   r,x,d=get(u)
   if x is None:
    print(u,r.status_code,flush=True)
    retries=(retries+1 if r.status_code==503 else 0)
    if retries>=3:break
    continue
   retries=0
   if d and 'initialState' in d:continue
   title=' '.join(x.xpath('//title/text()')).strip()
   tagset='//h1|//h2|//h3|//h4|//h5|//dt|//li/strong|//article//a|//div/p/strong|//b'
   names=[]
   for tag in x.xpath(tagset):
    txt=norm(' '.join(tag.itertext()))
    if txt and len(txt)<99 and txt not in names:names.append(txt)
   prior[u]={'url':str(r.url),'date':today(),'title':title,'names':names[:90]}
   p.write_text(json.dumps(prior,ensure_ascii=False));print(u,'|',title[:44],'|',' | '.join(names[:8]),flush=True)
  except Exception as e:print(u,repr(e),flush=True)
if __name__=='__main__':scan(sys.argv[1],Path('desk/'+sys.argv[1]+'.urls').read_text().splitlines())
