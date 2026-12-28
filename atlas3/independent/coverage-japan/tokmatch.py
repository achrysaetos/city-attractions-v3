"""Exact postal and street matches and name alternatives for human review."""
from scan import *
import re,unicodedata,math
from collections import defaultdict
c='ty';tc=j('candidate/ty.json');tf=j('final/ty.json')['rows']
f={z['key']:z for z in tf};a={z['key']:z for z in tc};
d=j(B/'ty.audit.json');ds=list(d.values())
def clean(s):
 s=unicodedata.normalize('NFKC',s).lower().replace('丁目','chome').replace('番地','-').replace('–','-').replace('−','-')
 s=re.sub(r'(\d)\s*chome\s*-?\s*',r'\1-',s)
 s=re.sub(r'(?<=\d)\s*番\s*',r'-',s)
 s=re.sub(r'(?<=\d)\s*号(?!館)','',s)
 return s
def getflags(t):
 s=clean(t)
 zipcodes=set(re.findall(r'(?<!\d)\d{3}-\d{4}(?!\d)',s))
 s=re.sub(r'(?<!\d)\d{3}-\d{4}(?!\d)','',s)
 streetno=set(re.findall(r'(?<!\d)\d{1,3}-\d{1,3}(?:-\d{1,3})?(?!\d)',s))
 return zipcodes,streetno
def words(s):
 s=clean(s)
 words=re.findall('[a-z]{4,}',s)
 return set(words)-set('japan tokyo city chome prefecture floor basement building kyoto store restaurant kitchen sushi honten main ichiran shibuya silver jojoen minato ward branch city hotel chuo koto'.split())
idx=defaultdict(set);ip=defaultdict(set);nidx=defaultdict(set)
for k,x in a.items():
 for v in [x]+x['obs']:
  if v.get('addr'):
   p,st=getflags(v['addr'])
   for l in p:
    for t in st:idx[l,t].add(k)
   for t in st:ip[t].add(k)
  for w in words(v['name']):nidx[w].add(k)
def pairset(v):
 p,st=getflags(v['addr'])
 pset=set()
 for l in p:
  for t in st:pset.update(idx[l,t])
 if not pset:
  for t in st:
   for k in ip[t]:
    if words(v['addr'])&words(a[k]['addr']):pset.add(k)
 if not pset:
  for w in words(v['name']):
   if len(nidx[w])<12:pset.update(nidx[w])
 return pset
def opts(l,h):
 for ii in range(l,h+1):
  v=ds[ii-1]
  p=pairset(v)
  print(ii,v['name'][:23],'=','; '.join(('*'if k in f else'')+k+' '+a[k]['name'][:25]for k in sorted(p,key=lambda k:(k not in f,a[k]['g']!='F',a[k]['v']<100))[:6])if p else '-')
def check(ix):
 for i in ix:
  v=ds[i-1]
  print(i,v['name'],v['addr'])
  for k in pairset(v):
   x=a[k];print(' ',k,x['name'][:20],x['addr'][:81])
if __name__=='__main__':opts(int(sys.argv[1]),int(sys.argv[2]))
maptext="""2=w36794 3=w36795 4=w911840 5=w450562 6=w401164 7=w431582 8=w83893 9=t1662837 10=w1071504 11=w378493 13=w401038 14=w119659 15=w79680 16=w83802 17=w433196 18=t7155278
20=w381630 21=w399445 22=w389147 23=w546153 24=w367700 25=w379474 26=w368565 27=w119193 30=w5807231 31=w1433622 33=w418227 34=w422960 36=w370813 37=w79673 38=w419671 40=w381096 41=w120393 42=w447403 43=w911846 44=w381099 45=t6513261 46=w115278 47=w454371 48=w115970 50=w907533 51=w121050 53=w476983 54=w382518 55=w387414 56=w839434 58=w460524 59=w389231 60=w412892 61=w3632862 62=w1072338 64=w381111 66=w115967 
67=w377580 69=w425048 70=w6843442 71=w460522 74=w381029 75=w3543338 77=w115328 78=w413124 79=w401521 80=w1072345 81=w434632 83=w381658 85=w1251945 86=w399412 87=w381053 88=w381019 91=w120275 93=w1569645 96=w1071548 97=w1251989 98=w912523 100=w367687 101=w1072553 103=w467128 104=w381100 105=w461596 106=w470133 107=w1455117 108=w381056 110=w367677 111=w381319 114=w381037 115=w861120 116=w6336254 118=w406221 123=w1279736 124=w369982 125=w465162 126=w381641 127=w7954879 128=w370262 129=w376399 130=w3577956 131=d4499138 132=w1072550
135=w454372 136=w460452 139=w4109597 140=w419480 142=w4152720 143=d13836045 144=w397200 145=w1072351 146=w3596586 148=w478500 150=w381095 152=t6826459 153=w432374 160=w3496783 161=w1071493 164=d14906740 165=w1251932 167=w1072710 168=w1911786 169=w369183 170=w381080 171=w450470 172=w115966 178=w1251895 183=w2971504"""
pairs={int(t.split('=')[0]):t.split('=')[1]for t in maptext.split()}
def check_pair(i,k):
 x=a[k];p=ds[i-1]
 q=evaluate(c,'F',x['obs']+[dict(p,platform='c')])
 return x,p,q
