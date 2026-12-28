from current import *
from subprocess import run as sub
sites.update(brass='https://brassliondistillery.com/',wangcontacts='https://cnygoodies.com.sg/elements/pages/contact/')
def menu():
 p=base/'cocktails.txt'
 if p.is_file():return
 url=next(u for n,u in read(base/'alley.json')['links'] if n=='Alleybar Signature Cocktails')
 host=urlsplit(url).hostname
 assert host=='d6734327-b09b-4c04-bc41-4feac037c7d7.usrfiles.com' and url.endswith('.pdf')
 if host in avoid() or 'usrfiles.com' in avoid():return
 try:r=httpx.get(url,timeout=25,follow_redirects=False)
 except httpx.RequestError as e:print(type(e).__name__,str(e));return
 status=str(r.status_code)
 print('cocktail menu',status,len(r.content))
 with (base/'network.tsv').open('a')as f:print(datetime.datetime.now(datetime.timezone.utc).date().isoformat(),status,url,len(r.content),sep='\t',file=f)
 if status=='200' and r.content[:4]==b'%PDF' and len(r.content)<20000000:
  t=sub(['pdftotext','-','-'],input=r.content,capture_output=True,timeout=20)
  p.write_text(url+'\n'+clean(t.stdout.decode('utf-8',errors='replace'))[:3500])
if __name__=='__main__':
 run(['brass','wangcontacts'])
 menu()
