import httpx,sys
from pathlib import Path
from urllib.parse import quote
def get():
 for fam,fn in [('newsreader','Newsreader[opsz,wght].ttf'),('dmsans','DMSans[opsz,wght].ttf')]:
  Path('fonts').mkdir(exist_ok=True)
  for file in [fn,'OFL.txt']:
   url='https://raw.githubusercontent.com/google/fonts/main/ofl/'+fam+'/'+quote(file)
   r=httpx.get(url,follow_redirects=True);print(fam,file,r.status_code,len(r.content))
   if r.status_code==200:Path('fonts/'+fam+('.ttf' if file==fn else '.txt')).write_bytes(r.content)
if __name__=='__main__':get()
