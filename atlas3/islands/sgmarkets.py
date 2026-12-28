from sgpick import *
def hawkers():
 u=getdocs()['w1948040_4']
 m,b=fetch(u)
 s=b.decode('utf8','replace').replace(r'\"','"')
 out={}
 for ix in re.finditer(r'{"id":"[0-9]+","title":"',s):
  try:x,_=json.JSONDecoder().raw_decode(s[ix.start():])
  except ValueError:continue
  if x.get('category')!='hawker_cleaning_renovation' or x['id'] in out:continue
  out[x['id']]=x
 return out
if __name__=='__main__':
 a=hawkers();print(len(a));fields='id title foodstall marketstall address lat lng status startDate endDate closureType'.split()
 savetab('sg.nea.derived',[[str(t.get(k,'-')) for k in fields] for t in a.values()])
