for n,g in GUIDES.items():
 if g["modified"] and g["published"] and g["modified"]<g["published"]:
  g["modified"]=""
 if g['publisher']=='Osaka Metro NiNE':
  if g['guide'] in {'G311','G330'}:g['title']=idx()[n][6].split(' | Osaka Metro')[0]
for m in LEADS:
 if m["guide"]=="G348" and int(m["mention"].split(".")[1])>=14:
  m["detail"]="角田町5-15 HEPファイブ 1F OSAKAたこ焼マーケット"
for n,g in GUIDES.items():
 if g['publisher']=="Japan National Tourism Organization" and len(g['title'])<18:
  heading=cc(n,'//h1')
  if heading and len(heading[0])<120:g['title']=heading[0]
 if n=="35":g["title"]=idx()[n][6].split(' | ')[0]
for n,g in GUIDES.items():
 if g['publisher']=='Japan National Tourism Organization':g['kind']='Official national visitor service'
 if g['publisher']=='大阪中心 · Chuo Ward':g['kind']='Municipal visitor service'
 if g['publisher']=='anna':g['kind']='Regional lifestyle editorial'
 if g['publisher']=='The Guardian':g['kind']='Newspaper travel editorial'
 if g['publisher'].startswith('do-ya?'):g['title']=g['title'].split(' | 大阪駅周辺ガイド')[0]
 if n in {"45","145","287","299"}:
  g["note"]=(g["note"]+" Historical stage entry. Local guide 541 dates Shochikuza’s last performance to May 26, 2026.").strip()
 if n in {"287","420","438"}:
  g["note"]=(g["note"]+" For temporary access limits at Mitsu Park see article 427.").strip()
 if n in {"45","110","116","274","503","531"}:
  g["note"]=(g["note"]+" Glico sign work is flagged in article 420.").strip()
 if n=="541":g["title"]=g["title"].split(" ｜ 大阪ルッチ")[0]
for m in LEADS:
 if m["guide"]in {"G045","G145","G287","G299"}and "shochikuza"in m["sourceName"].lower():
  m["detail"]=(m["detail"]+" · "if m["detail"]else "")+"Historical venue, last performance May 26, 2026 (article 541)"
