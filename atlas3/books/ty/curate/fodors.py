omit('143','Neighborhood links with truncated teaser text, rather than a destination guide.')
def fodors_articles(series,default,changes,take,skip='',splits={}):
 n,*parts=series
 data=[x for k in series for x in fo(k)]
 types={int(j):c for c,s in changes.items()for j in ids(s)}
 out=[];cats=''
 for j,(s,a)in enumerate(data,1):
  if str(j)in ids(skip):continue
  for v in splits.get(j,[(s,a)]):
   out.append(v);cats+=types.get(j,default)
 G(n,cats,out,parts=parts,take=take,note="Editorial venue descriptions and listed addresses. The collection has no single update date. Some individual details may be obsolete.")
fodors_articles([128,283,296,308],'F',{'E':'62'},'Four pages of restaurant selections. Omits Kawatoyo in Narita and Kasuga in Kawagoe.',skip="4 53")
fodors_articles([136,320,331,342,350],'S',{'A':'6 18 36 53 64 106 123 129','E':'13 31 33 41 48 49 69 86 109 113','R':'11 29'},'Five pages of sights. Omits the Narita, Kawagoe and Maihama stops, a repeated Japanese Sword Museum card, the obsolete Toshima-en park and the Idemitsu listing pending reopening confirmation.',skip="7 38 42 44 55-56 66 71 111-112 121")
fodors_articles([150,358,366,373],'R',{'A':'26 31 84 85 116'},'Four pages of shopping suggestions. The two entries for Japan Traditional Crafts Aoyama Square at the same address are merged.',skip='59')
fodors_articles([157,380],'F',{'E':'8 9 14 22 23 25 29 30 33 36 37 39 47'},'Two pages of Tokyo nightlife, with live performance, dancing and karaoke distinguished from drinks.')
fodors_articles([163],'E',{},'Performance venues and festivals. Splits two distinct halls in a shared article entry and excludes the obsolete Akasaka Blitz listing.',skip='1',splits={7:[("New National Theater","1–1–1 Honmachi, Tokyo, 151-0071"),("Tokyo Opera City Concert Hall","Shared card with New National Theater, verify separate entrance")]})
