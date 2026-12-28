from current import *
from subprocess import run as sub
sites.update(brassfind='https://brassliondistillery.com/pages/find-us',brassvisit='https://brassliondistillery.com/pages/visit-us',malayan='https://themalayancouncil.sg/outlet-dunlop/')
def menu():
 p=base/'dunlop_menu.txt'
 if p.is_file()or 'themalayancouncil.sg'in avoid():return
 url='https://themalayancouncil.sg/wp-content/uploads/2026/01/dunlop-final_compressed_91602.pdf'
 assert any('/wp-content/uploads/2026/01/dunlop-final_compressed_91602.pdf' in gzip.open(f,'rt').read()for f in (root/'islands/cache/themalayancouncil.sg').glob('*.gz') if read(f.with_suffix('.json'))['url']=='https://themalayancouncil.sg/')
 try:r=httpx.get(url,timeout=25,follow_redirects=False)
 except httpx.RequestError as e:print(type(e).__name__,str(e));return
 status=str(r.status_code)
 print('Dunlop menu',status,len(r.content))
 with (base/'network.tsv').open('a')as f:print(datetime.datetime.now(datetime.timezone.utc).date().isoformat(),status,url,len(r.content),sep='\t',file=f)
 if status=='200' and r.content[:4]==b'%PDF' and len(r.content)<24000000:
  t=sub(['pdftotext','-','-'],input=r.content,capture_output=True,timeout=20)
  s=clean(t.stdout.decode('utf-8',errors='replace'));p.write_text(url+'\n'+'\n'.join(s[m.start()-45:m.end()+94]for m in re.finditer(r'kirai|dunlop|ondeh|ribs|rendang|lobster|lemak|asam pedas',s,re.I))[:3000])
if __name__=='__main__':
 run(['malayan','brassfind','brassvisit'])
 menu()
