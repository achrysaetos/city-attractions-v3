from pantry import *
from eventcheck import *
import sys
def shortmail(i,r,sourceMap,mode):
 g=r['area']
 a=re.sub(r'(?:Japan, 〒[\d-]+ )?Tokyo, [^,]+ (?:City|Ward), ','',r['addr'])
 a=re.split(r'(?:, )?(?:(?:[^,]* )(?:Ward|City)|Tokyo)\b',a)[0].strip(', ')
 n=r['name']
 tags=' '.join([x for x in r['tags']if x not in ('Restaurant','Japanese restaurant')][:2])
 o=' '.join(f"{a['platform']}{float(a['r']):g}/{a['v']}" for a in r['obs'])
 f=sourceMap.get(i,'-')
 w=next((s for s in r['alt']if re.search('[ぁ-ゟァ-ヿ一-龯]',s) and s!=n),'')
 cols={'m':f,'n':n[:29],'l':w[:23],'p':g,'o':o,'t':tags[:29],'a':a[:47],'u':r['web'].split('?')[0][:76],'g':r['g'],'k':r['key']}
 print(i,*[cols[x]for x in mode if cols.get(x)])
def meal(spec='',mode='mnpo',complete=''):
 sets=bins(bool(complete)); src={}
 for k,b in [('I','tf1'),('J','tf2'),('K','tf3'),('L','tf4')]:
  if not Path(b+'.urls').exists():continue
  src.update({u:k+str(i+1)+('+' if paths(u)[1].exists() else '-'if paths(u)[0].exists()else '?')for i,u in enumerate(Path(b+'.urls').read_text().splitlines())})
 sourceMap={}
 for b in ['tf1','tf2']:
  for j,u in [l.split('\t')for l in Path('edit/'+b+'.source').read_text().splitlines()]:
   if u in src:sourceMap[j]=src[u]
 select=spec.split()
 for cat,rows in sorted(sets.items()):
  chosen=[(i,r)for i,r in rows if not select or i in select or cat in select]
  if chosen:
   print('#',cat,len(chosen))
   for i,r in chosen:shortmail(i,r,sourceMap,mode)
if __name__=='__main__':meal(*sys.argv[1:])
