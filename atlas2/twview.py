from official import *
c='tw';d=all_rows(c);rr=candidates(c,d)
for idx,z in enumerate(rr[:400],1):
 a=z['name'][:23];adr=re.sub(r'(,? Taiwan [0-9]+$|,? (Taipei|Taichung|Hsinchu|New Taipei|Hualien|Tainan|Keelung|Kaohsiung) City|, [a-zA-Z]+ Village)','',z.get('addr') or '')
 adr=adr.replace(' Road',' Rd').replace(' Section ',' S').replace(' District','').replace(' Township','').replace('No. ','').replace('號','')
 k=z['key'];u=valid(z.get('website'));m=load(meta(u)) if u and meta(u).exists() else {}
 title=m.get('title','');tt=title[:24] if any(ord(a)>3000 for a in title) else ''
 print(k,a,z['area'].replace(' County',''),adr[:36],tt)

