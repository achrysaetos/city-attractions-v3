from siteedit import *
for c,k,issue,conf,evidence,note in rows('independent/routes/changes.tsv')[47:]:
 if c=='hk' and k.startswith('w861369') or k in ('w5145506.access','w126782','w461643.start'):continue
 a=Edition(c)
 if c=='ky':
  v=next(r for r in rows('context/ky.tsv') if r[0]==k)
  amend('ky','tsv',[v[:4]+[note]],sub='context')
 elif k=='w30898.access':
  link='https://www.hiking.gov.hk/news'
  a.put('access',['w30898','Rest area works',link,note])
  a.discovery([['S','High Island Reservoir East Dam',link,'2026-12-28',note,'w30898']])
 elif k in a.notes:a.edit(k,issue,tip=note)
 else:
  v=next(r for r in rows('staging/'+c+'.walks.tsv') if r[0]==k)
  a.put('walks',[k,note,v[-1]])
