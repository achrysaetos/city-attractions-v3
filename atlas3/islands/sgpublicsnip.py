from sgpick import *
import html as h
def snip(k,pattern):
 u=getdocs()[k];m,b=fetch(u)
 if m.get('code')!=200:print(k,'-');return
 s=b.decode('utf8','replace')
 for code,c in [('002F','/'),('003C','<'),('003E','>'),('0026','&'),('00A0',' '),('2013','–'),('2019','’'),('00AE','®')]:s=s.replace('\\u'+code,c).replace('\\u'+code.lower(),c)
 s=h.unescape(s).replace(r'\n',' ').replace(r'\r',' ').replace(r'\t',' ')
 s=' '.join(re.sub('<[^>]*?>',' ',s).split())
 seen=set();ms=[]
 for sea in re.finditer(pattern,s,re.I):
  if sea.start()<36:continue
  r=s[sea.start()-22:sea.start()+int(os.getenv('L',112))]
  if r not in seen:ms.append(r);seen.add(r)
 print(k,len(ms),' | '.join(ms[int(os.getenv('A',0)):int(os.getenv('A',0))+int(os.getenv('N',2))]))
if __name__=='__main__':
 for a in sys.argv[1:]:
  k,p=a.split('|',1);snip(k,p)
