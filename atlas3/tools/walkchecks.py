from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.rule import *
# Prefix + = related, / = outside, ! = outside remit, @ = administration, ? = missing.
raw={
'sh':'t555055 c91002 @ @ @ @ @ c24302219 @ +c10520291 @ c86058 !',
'ty':'t321129 t320525 / / +t1373790 @ +w36863 t320511 t320044 t554175 @ @ +w480326 ? @ +w415270 @ @ @ @ t1373795 t2013389 +w126968 +t9856636 @ t1058190 +w117132 +w2269302 t1022216 +w741720 +w762368 @ +w31891 +w27208 t1200230 ? +w437338 +w969 +t10794268 ? +t1373671 c10572510',
'ky':'@ @ @ @ c10559113 @ / @ ?',
'os':'w37316 +w866 @ +j3080663197 ? ? ? ? ? t320978 +w37106 w870 c10524207 / +w865 +w55901 @ ? ?',
'sz':'! c10532517 @ w6588524 @ t554669 c10532517 @ @ @ @ t552640 t554669',
'bj':'@ @ @ @ t3579324 @ c100974 c87891 ? +c10524273 c10524169 +c90794 ? @ ! +c76608 ?',
'tw':'+w116931 @ @ @ w1145204 @ / @ @ @ @ @ @ / t6623510 @ +w532679 @',
'hk':'c76016 c10524148 @ t2050632 t593158 w121633 c10524147 t589348 +w121624 +w385470 t315461 w64 t593165 t593139 @ ? c78475 t2050639 t2210636 ? ? ? ? t16698660 ? +w4401200 t2226385 +w437245 +w36854',
'sg':'@ c80615 @ t317436 @ @ @ c80616 t22834159 t3460002 t3915753 @ @ +t2344138 t2062367 ? @ ? @ @ @ @ t2371793 ? @ +w67877 ?'}
scope={
 'tyW03':'Enoshima is in Fujisawa, Kanagawa Prefecture.',
 'tyW04':'Yokohama is a separate city in Kanagawa Prefecture.',
 'osW14':'Sakai is outside Osaka City.',
 'kyW07':'Uji is a separate city in Kyoto Prefecture.',
 'twW07':'Tamsui is a district of New Taipei City.',
 'twW14':'Banqiao is a district of New Taipei City.',
 'shW13':'Overnight lodging is outside the atlas.',
 'bjW15':'Overnight lodging is outside the atlas.',
 'szW01':'An administrative committee is outside the purpose of a travel atlas.',
 'szW07':'This variant of the English name refers to the same border street as Zhong Ying Jie.',
 'szW13':'The guide contains two Shekou references.',
 'hkW03':'A large urban region. The rail station with this name is a different place.',
 'hkW15':'A region too extensive for a single walk.',
 'twW01':'The observatory, shopping centre and entire tower are not interchangeable.',
 'hkW08':'The residential and business quarter is separate from Wan Chai station.',
 'hkW29':'An individual address in a wider nightlife district.',
 'tyW38':'The palace is one visit in a much larger neighborhood.',
 'tyW30':'Koenji Pal covers a nearby commercial street, not the northern quarter.',
 'tyW36':'The park has a listing but does not represent the neighborhood as a whole.',
 'shW01':'Pudong New Area is a vast district. A more focused visit such as Lujiazui needs its own evidence.',
 'tyW41':'The bridge is a feature within the commercial district.',
 'sgW05':'The shopping mall alone cannot measure Tanglin as a district.',
 'sgW23':'The estate has its own evidence apart from Tiong Bahru Market.'}
def compile_w():
 out=[]
 for c,vals in raw.items():
  rows=read(root/'checks'/f'{c}.W.check.json')
  assert len(vals.split())==len(rows),(c,len(vals.split()),len(rows))
  for x,s in zip(rows,vals.split()):
   kind={'+':'related','/':'outside','@':'broad','?':'gap','!':'scope'}.get(s[0],'direct')
   why=scope.get(x['code'],{'broad':'A district or broad region on the map. Test individual walks and venues within it separately.','gap':'No confident paired rating for this exact neighborhood or street in the search.','related':'A narrower destination, nearby feature or larger district is available. It cannot supply ratings for this exact place.'}.get(kind,'-'))
   out.append([x['code'],kind,s.lstrip('+') if kind in ['direct','related']else'-',why])
 return out
def compile_m():
 out=[]
 direct={}
 notes={a:(b,c,d)for a,b,c,d in tsv(root/'calibration/bib-notes.tsv')}
 for str0 in (root/'calibration/bib-direct.txt').read_text().splitlines():
  if str0.startswith('#')or not str0:continue
  c,*vals=str0.split()
  orig={r[0]:r[2].split()[0]for r in tsv(root/'initial'/f'{c}.M.short.tsv')}
  for v in vals:
   k=c+'M'+v[:2];direct[k]=v.split('=')[-1]if'='in v else orig[k]
 for c in ['tw','hk','sg']:
  for x in read(root/'checks'/f'{c}.M.check.json'):
   k=x['code']
   row=list(notes.get(k,('direct',direct[k],'-')if k in direct else ('gap','-','No confident branch-level visitor match. This is an evidence gap.')))
   out.append([k,*row])
 return out
if __name__=='__main__':
 for name,f in [('neighborhood',compile_w),('bib',compile_m)]:
  data=f()
  (root/'calibration'/f'{name}-map.tsv').write_text(''.join('\t'.join(row)+'\n'for row in data))
  print(name,len(data),Counter(r[1]for r in data))
