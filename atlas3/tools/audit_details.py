def features(table,csvfile,REGR,tab,sc,cities):
 out={}
 guide=lambda n:csvfile(REGR/(n+'.csv'))
 def comp(rows,k):return sum(int(x[k])for x in rows)
 body=[]
 controls=list(table('Checks/Guide-totals'))
 for k,title in [('City','City overviews'),('Neighborhoods','Neighborhoods'),('Bib Gourmand','Bib Gourmand'),('Shopping','Shopping'),('Activities','Activities')]:
  a=[x for x in controls if x['Test']==k]
  row=[title]+[comp(a,t)for t in ['Entries','Direct','Direct selected','Direct below','Direct failed visitor test','No record']]
  if k=='Bib Gourmand':
   out.update(zip(['bib','bdir','bpick','blow','bdecl','bgap'],row[1:]))
  body.append(row)
 out['controltable']=tab(['Test','Entries','Exact','Ranked','Low evidence','Declined','No record'],body,label='Separate source comparisons',
 tip='Entries include regional exclusions, broad or uncertain matches and unresolved listings. Exact counts matches to a specific candidate. Ranked, Low evidence and Declined are subsets of Exact. A missing match in the control can have a later follow-up elsewhere.')
 tw=sc['tw']['local']
 out.update(localn=tw['n'],localmatch=tw['direct'],localkeep=tw['selected'],localunder=tw['results']['Below threshold'],localgap=tw['modes']['gap'])
 names=[r for r in guide('Name-groups')if int(r['Guide mentions'])]
 out['nameset']=len(names)
 out['manual']=sum(x['Editorial check']=='Yes' for x in names)
 out['literal']=sum(x['Match basis'].startswith('Literal') for x in names)
 out['searchonly']=sum(x['Match basis']=='Search'for x in names)
 assert out['nameset']==out['manual']+out['literal']+out['searchonly']
 pool={(x['Topic'],x['City']):int(x['Eligible groups'])for x in guide('Sample')}
 out['eligiblepool']=sum(pool.values())
 out['samplematch']=sum(x['Direct guide link']=='Yes'for x in guide('Sample'))
 out['samplekept']=sum(bool(x['Revised rank'])for x in guide('Sample'))
 out['sampleadd']=sum(x['Pick decision']=='Guide discovery'for x in guide('Sample'))
 out['articlehits']=sum(int(x['Revised pick links'])>0 for x in guide('Register')if x['Layer']=='Guide')
 out['operators']=sum(x['Role']=='Operator' for x in guide('Register')if x['Layer']=='Guide')
 out['ref']=sum(x['Layer']=='Reference' for x in guide('Register'))
 out['old']=sum(z['vintage'].get('Before 2020',0)for z in cities.values())
 out['undated']=sum(z['vintage'].get('Undated',0)for z in cities.values())
 out['newest']=sum(z['vintage'].get('2024–26',0)for z in cities.values())
 out['rechecks']=sum(x['Recheck']=='Matched'for x in table('Checks/Directory-rereads'))
 out['sightcheck']=sum(int(x['Selected now']=='Yes' and x['Recheck']=='Matched')for x in table('Checks/Directory-rereads'))
 out['variants']=sum(len(z['stats']['reversals'])for z in sc.values())
 return {k:f'{v:,}' if type(v)==int else v for k,v in out.items()}
