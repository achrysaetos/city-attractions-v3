"""Implement checked changes from the route review. Append new routes separately."""
from siteedit import *
def apply(c):
 a=Edition(c)
 walks={z[0]:z for z in rows(f'staging/{c}.walks.tsv')}
 updates=rows('independent/routes/changes.tsv')[1:47]
 def source(k,label,path,why):
  d=rx('raw/visit/'+path+'.json');url=d['url'];assert url.startswith('https:')
  a.put('access',[k,label,url,why])
  a.discovery([[a.notes[k][1],a.notes[k][3],url,d['accessed'][:10],why,k]])
 for city,key,issue,confidence,evidence,txt in updates:
  if city!=c or key=='Behind the walls of Gion':continue
  if key in walks:
   if key=='A garden of contrasts':txt=txt.replace('Enter at Tanglin Gate, south of the first pin.','Enter at Tanglin Gate.')
   if key=='A bumboat from Changi':txt=txt.replace('for a daytime low tide at Chek Jawa.','for Chek Jawa at low tide in daylight.')
   a.put('walks',[key,txt,walks[key][2]])
   continue
  k,_,tag=key.partition('.')
  assert k in a.notes,(c,key)
  if tag=='pinnote':
   if k=='c134063452':
    a.put('pins',[k,'40.432004','116.558803','https://www.openstreetmap.org/node/5257832915',txt]);continue
   z=next(r for r in rows(f'staging/{c}.pins.tsv')if r[0]==k)
   a.put('pins',z[:4]+[txt])
  elif tag=='access':
   title,f={'w461643':('Trail closed','rrQixing'),'w79224':('Partial trail closures','rrXiangDec')}[k]
   source(k,title,f,txt)
  else:
   assert not tag
   if k=='w461643':txt='Ask the park whether the Lengshuikeng trail is open before setting out. Allow about 2 km each way, with steep stone steps. Pack a wind layer and wear shoes with grip.'
   a.edit(k,issue,tip=txt)
 if c=='tw':
  a.put('start','w461643|Check before hiking|Lengshuikeng trailhead|25.166162|121.563312|n5594142817')
  a.put('address','w126782|Lane 71, Section 4, Zhongshan North Road, Zhongshan District, Taipei')
  a.edit('w126782','The marker near Zhongshan North Road starts a longer loop than the map distance to the night market suggests. Some side steps have shown construction signs.',tip='From the Zhongshan North Road entrance follow signs to Old Place lookout. Allow about 1.8 km each way and daylight to come back. Follow signed detours around any closed steps.')
  for k,why in [('rrXiang','The trail office reports diversions near Six Boulders.'),('rrXiangJul','Phased work runs through 13 April 2027.')]:
   z=rx('raw/visit/'+k+'.json')
   a.discovery([['S','Elephant Mountain',z['url'],z['accessed'][:10],why,'w79224']])
 if c=='hk':
  a.put('start','t2228870|Board in Central|Central Star Ferry Pier 7|22.286935|114.161145|w1483823682')
  a.edit('w861369','The visitor centre closed in July. Start from the public road junction instead.',tip='Start at Tai Mo Shan Road where it meets Route Twisk. Walk uphill to the public viewpoints. Stay out of the summit radar compound and bring layers for sudden changes in weather.')
  a.more('w861369|n5362863100|Tai Mo Shan Road at Route Twisk, New Territories|Begin at the junction near Rotary Park. The nearby visitor centre has closed.')
  a.put('prior','w861369|w861369|Use the public road junction near Rotary Park as the starting point. The visitor centre is closed and access to the summit radar facilities is restricted.')
  source('w861369','Visitor centre closed','rrHKnews','The park bulletin reports the visitor centre closed from 1 July 2026 until further notice. Plan for an outdoor visit and check mountain conditions before setting out.')
  source('w5145506','Weekend traffic controls','rrHKnews','Tai Tong Shan Road has traffic restrictions from 7 am to 7 pm on weekends and public holidays through 17 January 2027. Allow for the road approach on foot.')
  a.edit('w6165272','Street numbers differ between the guide and map. Both give Po Wing Building. Use the named shop and unit at that building.',tip='Look for Shop F in Po Wing Building on Lee Garden Road. Ask for the Napoleon tart and check the next bake time if the tray is empty.')
  a.put('address','w6165272|Shop F, Po Wing Building, Lee Garden Road, Causeway Bay, Hong Kong')
 if c=='ky':
  a.edit('w36789','A single walk takes in both streets. The continuation to Yasaka Street is at the top of the Ninenzaka steps.',tip='Descend from Kiyomizuzaka to the shops on Ninenzaka before the crowds. For Yasaka Pagoda, return to the top of the Ninenzaka steps and take the lane west.')
  a.edit('w5254','Make both daytime access and the optional evening visit clear for the connected walk.',tip='Enter through the west gate at the end of Shijo and cross the precinct toward Maruyama Park. For the lanterns come back at dusk.')
  a.put('walks','From the veranda to the wheel|Come early for the terrace at Kiyomizudera and walk down Sannenzaka. Detour onto Ninenzaka for the wooden shopfronts. Return to the top of its steps and head west on Yasaka Street for a booked pottery lesson. Beyond the pagoda, look back up the slope.|w777 w36789 j3030237582 w115685')
if __name__=='__main__':
 for c in sys.argv[1:]:apply(c)
