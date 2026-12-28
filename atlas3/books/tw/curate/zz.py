# QA of visible dates, byline labels and branch locations.
for n in ('41','131','482'):
 meta=GUIDES[n]
 if meta['modified'] and meta['modified'] < meta['published']:meta['modified']=''
assert '2025/11/14 taiwanscene' in fullbody(395)
GUIDES['395']['published']='2025-11-14'
for meta in GUIDES.values():
 meta['byline']=meta['byline'].removesuffix(' 刊登')
 meta['title']=meta['title'].removesuffix(' - Taiwan Obsessed')
# Same-guide information or explicitly cross-referenced directions in this book.
details={
'G052.03':'Near Chiang Kai-shek Memorial Hall',
'G055.08':'Near Taipei City Hall MRT',
'G055.10':'Ximending',
'G056.03':'Taipei 101, Xinyi',
'G056.06':'Xinyi complex',
'G056.07':'Near Taipei City Hall MRT',
'G056.08':'Zhongxiao Fuxing and Zhongxiao Dunhua MRT branches',
'G056.10':'Tianmu',
'G056.11':'Ferris wheel mall, Dazhi (G239)',
'G056.16':'Nanjing Sanmin MRT (G070)',
'G056.17':'1 Alley 4, Lane 36, Section 5, Minsheng East Road (G311)',
'G056.18':'Songjiang Nanjing MRT (G070)',
'G056.19':'Dadaocheng (G051)',
'G056.40':'Next to Binjiang Market (G196)',
'G065.03':'Taipei 101, Xinyi',
'G065.04':'South entrance of Taipei 101',
'G065.05':'Southeast of Taipei 101',
'G065.06':'Near Taipei 101',
'G065.08':'Xinyi, elevated walkway from Taipei 101',
'G065.09':'Xinyi complex',
'G065.10':'Shin Kong Mitsukoshi Xinyi A8',
'G065.11':'12 Songshou Road (G218)',
'G065.12':'Near Taipei 101',
'G065.13':'Old location near Taipei 101. Now in Da’an (G069)',
'G065.17':'Taipei 101',
'G065.18':'Taipei 101, 86F',
'G069.11':'53 Lane 160, Section 1, Dunhua South Road, Da’an (G446)',
'G075.11':'Two Taipei locations',
'G075.14':'Guting',
'G075.16':'Multiple Taipei branches',
'G075.18':'Multiple Taipei branches',
'G075.19':'Multiple branches',
'G077.12':'Huashan Market, Shandao Temple MRT (G052)',
'G077.18':'Next to Binjiang Market (G196)',
'G175.14':'2 Section 3, Civic Boulevard, Zhongzheng (G219)',
'G181.09':'Branch unspecified. See Ximen (G208) and Shilin (G061)',
'G227.13':'Da’an',
'G227.14':'Xinyi Anhe MRT exit 2 (G093)',
'G227.15':'Xinyi (G069)',
'G227.16':'53 Lane 160, Section 1, Dunhua South Road, Da’an (G446)',
'G227.18':'Technology Building MRT exit 1 (G093)',
'G227.21':'Bookstore on 3F, Songshan Cultural and Creative Park (G226)',
}
for m in LEADS:
 if m['mention']=='G289.04':m['detail']=m['detail'].replace('號號','號')
 if m['mention'] in details:
  assert not m['detail']
  m['detail']=details.pop(m['mention'])
assert not details

