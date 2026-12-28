from siteedit import *
a=Edition('ty')
a.discovery([r for r in rows('independent/japan/ty.discovery.tsv')if r[-1]!='t25467182'and len(r)==6 and all(k in a.d for k in r[-1].split())])
z=rows('independent/japan/ty.time.tsv')
assert len(set(x[0]for x in z))==len(z)
for k,label,url,reason,tip in z:
 assert url.startswith('https://') and k in a.notes
 assert not re.search('[:;：；]',tip),(k,tip)
 a.put('access',[k,label,url,reason])
 if tip!=a.notes[k][7]:a.edit(k,'Moved schedule details into the date notice so the visit advice also works outside the affected period.',tip=tip)

