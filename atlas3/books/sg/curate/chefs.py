def ta(n):
 d=article(n);s=string(d)
 names=[string(x) for x in d.xpath('//h2|//h3|//h4')][1:-1]
 if n>=737:names=[x for x in names if re.match(r'^\d+\.',x)]
 names=[re.sub(r'^\d+[.]\s*','',x)for x in names]
 matches=list(re.finditer(r'Address:\s+([^|<>]{0,116}?)(?: Map| Call| Hours| Email| Web| Also featured| (?:[0-9]{1,2})\.|$)',s))
 ads=[m[1].replace('S(','Singapore ').rstrip(')') for m in matches]
 date=d.xpath('//meta[@name="published_date"]/@content')[0][:10]
 return names,ads,date,[s[m.start()-33:m.end()][:66] for m in matches]
for _n in [729,731]+list(range(733,743)):
 names,ads,pdate,_=ta(_n)
 names=[m for j,m in enumerate(names,1) if j not in {738:[3],739:[4,6]}.get(_n,[])]
 assert len(names)==len(ads)
 G(_n,'F',names,loc=ads,date=pdate,changed={733:'2024-10-04',734:'2023-10-27',735:'2025-06-03'}.get(_n,''),take='Venue headings with listed addresses, excluding businesses marked closed',note={731:'Check location changes, especially Sago House.',733:'Earlier list. Short postcode for Path. Check street and unit.',734:'Earlier list. Short postcode for one Marina Square outlet.',738:'The guide marks Ah Pui Tiong Bahru Satay as permanently closed. That listing is excluded.',739:'The guide marks Selera Rasa and Nusantara Singapore as permanently closed. Neither listing is included.',742:'Check branch names and location changes, including Hill Street.'}.get(_n,'Confirm current branch before using older addresses.' if _n>734 else ''))
M(730,'F','//h2|//h3|//h4',r='1-5',loc=['316 Joo Chiat Road, Singapore 427567','101 Penang Road, House of Tan Yeok Nee, Singapore 238466','117 Owen Road, Singapore 218923','26a Sago Street, Singapore 059021','87B Keong Saik Road, #03-00, Singapore 089170'])
M(732,'F','//h2|//h3|//h4',r='1-10',loc=['76 Tras St, Singapore 079015','43 Tanjong Pagar Rd, #01-02, Singapore 088464','19 Cecil St, Level 2, Singapore 049704','8 Purvis St, Singapore 188587','74A Amoy St, Singapore 069893','18 Teck Lim Rd, #02-01, Singapore 088390','52A Amoy Street, Singapore 069878','3 Neil Rd, #01-01, Singapore 088805','75 Duxton Rd, Singapore 089534','34 N Canal Rd, #01-01, Singapore 059290'])
G(719,'S S E S S','Lee Kong Chian Reference Library|National Archives|Oldham Theatre|Library@chinatown|bibliothèque centrale',alt={2:'National Archives of Singapore',5:'Central Public Library'},loc={3:'National Archives',4:'Chinatown Point',5:'Victoria Street'},lang='fr',date='2025-06-06',changed='2025-06-23',by='Jean-Michel Bardin',take='Named destinations in the guide to libraries and archives. Smaller branches known only by district are omitted.',note='Check screening and research collection access. Separate the archive from the cinema.')
omit('721 728','Seasonal food events or dated programmes for children. No lasting recommendation identified.')
omit('724 727','Catch article bodies not readable in the static page.')
