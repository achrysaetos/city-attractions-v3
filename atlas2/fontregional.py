from fonts import *
def regional():
 for lang in ('jp','sc','tc'):
  fam='notosans'+lang;fn='NotoSans'+lang.upper()+'[wght].ttf'
  for file in [fn,'OFL.txt']:
   p=Path('fonts/'+fam+('.ttf' if file==fn else '.txt'))
   if p.exists():continue
   url='https://raw.githubusercontent.com/google/fonts/main/ofl/'+fam+'/'+quote(file)
   r=httpx.get(url,timeout=40,follow_redirects=True);print(fam,file,r.status_code,len(r.content),flush=True)
   if r.status_code==200:p.write_bytes(r.content)
if __name__=='__main__':regional()
