from siteedit import *
def add(c):
 a=Edition(c)
 if c=='os':
  line=next(z for z in rows('independent/nomap/pins.tsv') if z[1]=='t27532084')
  k=line[1]
  a.put('address',[k,line[13]])
  a.put('pins',[k,*line[14:18]])
  a.put('reject',[k,'The Soemoncho shop offers short and full-day rentals beside Dotonbori. The styling and photo options are widely available, and the rating covers both shopping and rentals.'])
  a.discovery([['E',line[12],line[18],'2026-12-28','The operator lists this specific location, with short and full-day kimono rentals.',k]])
  return
 records=rx('release_risk/'+c+'.food.json')
 a.append(records)
 for cc,k,t,nam,stars,n,url,why in rows('release_risk/foodjoins.tsv')[1:]:
  if cc!=c:continue
  extra=next(o for o in records if o['key']==t)
  assert extra['joint']==k
  a.discovery([[a.d[k]['g'],nam,url,extra['date'],why,k+' '+t]])
if __name__=='__main__':
 for c in sys.argv[1:]:add(c)
