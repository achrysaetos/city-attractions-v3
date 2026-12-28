"""Second look at alternative visits after a front-runner was cut."""
from gaps2 import *
def supplemental(a):
 f=ROOT/'independent/coverage-japan'/f'{a.c}.ct-extra.json'
 extra=rx(f)
 a.append(extra)
 for x in extra:
  assert x['joint'] in a.d and x['platform']=='c',x
  a.discovery([['F',x['name'],x['listpage'],x['date'],'A matching restaurant name and street address add a separate Ctrip listing of '+str(x['r'])+' from '+str(x['v'])+'. Counts stay separate by platform.',x['joint']]])
def ky():
 a=Edition('ky')
 supplemental(a)
 extra_direct(a,'d2314286/F/t7240680')
 features(a,'t7240680')
 a.put('reject','d1478498|The founding Katsukura and the mural in the back give Shijo Higashinotoin character. The sesame, sauce and cutlets are familiar from the other branches. The distinctive breading and week-long demi-glace at Ichiban are a better reason to plan a meal around pork.')
def osaka():
 a=Edition('os')
 supplemental(a)
 a.append(rx('independent/coverage-japan/os.add.json'))
 extra_direct(a,'d5888865/F')
 features(a,'w1073517 d5888865 d10308438 d10559330')
 a.discovery([l for l in rows('independent/coverage-japan/os.discovery.tsv')if l[-1]=='w409198'])
 a.put('reject','d18176752|A quick gyoza meal at a widely available chain. The case for the specific filling, cooking style or setting here remains too weak for a detour.',
 'd14468110 d18176736 d18176730 w6298741 d16214489|For a dedicated cocktail outing, the selection of house infusions at Green Spot and the custom drinks at Nayuta give a clearer reason to plan the trip.',
 'w8019387|Tea, chamomile and wood smoke make a distinctive Shinsekai cocktail. The range of Japanese infusions at Green Spot gives a fuller introduction to local ingredients.')
def tw():
 a=Edition('tw')
 a.present("""d13386276|E|21|Ximen Wuchang Marble Arcade|小彈珠研究所 西門武昌店|Night market game|Play a Taiwanese night market game indoors. Pull back the spring and judge how much force will send the marble into a scoring pocket.|Find 26 Wuchang Street Section 2 in Ximending. Some maps label the arcade 小時候彈珠堂. Ask for one round to learn the board before buying more games.|https://www.facebook.com/childhood.ximending|A specialist indoor arcade with its own rating lets visitors learn this particular game on a short Ximending stop. The map marks a marble arcade at the same address under another name.""")
 a.legs2("""Ximen after the matinee|Inspect the brickwork of the Red House before you enter the pedestrian streets at Exit 6. On Wuchang Street try a round of the marble game. Turn west past Tianhou Temple for beef noodles, then look for the cinema ticket window at Hanko 60.|w19898 w443289 d13386276 w79101 w462491 w1461747""")
 addref(a)
def addref(a):
 for r in rows('independent/coverage-islands/recoveries.tsv')[1:]:
  if r[0]!=a.c or r[1] not in ('d13386276','w1081659','w4066504'):continue
  a.discovery([[r[3],r[9],q,'2026-12-28',r[14],r[1]]for q in r[16].split(' | ')])
def hk():
 a=Edition('hk')
 a.present("""w4066504|F|21|Ziafat, Harilela Mansion|-|Egyptian kitchen|Take the lift above busy Nathan Road for an Egyptian meal. Smoky aubergine and chickpeas make a useful contrast before a tajin of fish and potato.|Go to the sixth floor at 81 Nathan Road. Order the mutabbal and hummus beiruti together, then share the fish tajin.|https://www.afoodieworld.com/blog/2026/07/29/middle-eastern-restaurants-hk/|The branch and the Egyptian dishes are confirmed in the dining guide. The original alternative left the list. This upstairs dining room adds a distinctive option to the local South Asian kitchens.
w1081659|F|21|The Optimist, Wan Chai|-|Northern Spanish grill|The cooks use a revolving asador to grill whole fish and thick cuts of meat. A group can compare the texture of turbot on the bone with a pork txuleta.|Go upstairs at 239 Hennessy Road. Ask about the size and price of the whole fish before ordering and bring a card or mobile payment.|https://theoptimist.hk/|The usual tapas comparison missed a defining cooking method and a whole fish to share. Two platforms match this address. The two grills remain different, with beef the main draw at the Regent.""")
 a.put('reject','w1081239|The dry-aged bistecca and Tuscan broiler make a specific case. The charcoal grill and local history of the Regent steakhouse are a stronger reason for a dedicated steak dinner.',
 'w6907129|Sherry with pigeon paella stands out among the tapas. The revolving grill and whole turbot at The Optimist give a stronger reason to seek out Spanish cooking in Wan Chai.')
 addref(a)
if __name__=='__main__':
 for name in sys.argv[1:]:globals()[name]()
