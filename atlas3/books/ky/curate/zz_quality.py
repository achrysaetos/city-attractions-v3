# Some pages were scheduled in advance of issue. Keep published dates and suppress the editorial time preceding the release.
for n,g in GUIDES.items():
 if g['modified'] and g['published'] and g['modified'] < g['published']:g['modified']=''
 if g['publisher']=='Japan National Tourism Organization':g['kind']='Official national visitor service'
 if g['publisher']=='KYOTO SIDE':g['kind']='Official prefectural travel editorial'
 if g['publisher']=='みちくさガイド':g['kind']='Hotel operator travel editorial'
 if g['publisher']=='Japan Web Magazine':g['kind']='Commercial travel editorial'
 if g['publisher']=='The Guardian':g['kind']='Newspaper travel editorial'
