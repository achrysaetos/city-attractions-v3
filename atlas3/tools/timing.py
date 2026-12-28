"""Promote the consequential dated or access-dependent changes to visible labels. 
Use already read notices, retain the visit's own ratings and stable source ID."""
from siteedit import *

def china(c,s):
 a=Edition(c)
 x=rx(f'china/desk/detail-{c}.json')
 for row in s.splitlines():
  if not row:continue
  k,title,pattern,msg=row.split('|')
  ident=next(z['key']for z in a.d[k]['obs']if z['key']in x)
  t=x[ident]
  assert t['date']=='2026-12-27' and all(v in ' '.join([t.get('status')or'',t.get('notice')or'']) for v in pattern.split('|')),k
  a.put('access',[k,title,t['url'],msg])
  a.discovery([[a.notes[k][1],a.notes[k][3],t['url'],t['date'],msg,k]])
 return a

def logged(c,s):
 a=Edition(c)
 rd=rows(f'blind/{c}/team/{c}.discovery.tsv')+rows(f'staging/{c}.discovery.tsv')
 for row in s.splitlines():
  if not row:continue
  idx,k,title,txt=row.split('|')
  g,name,url,date,reason,who=rd[int(idx)]
  assert k in who.split() and url.startswith('https://') and k in a.notes,(k,idx)
  a.put('access',[k,title,url,txt])
 return a

def sh():
 a=china('sh',"""c69572753|Work in public areas|公共区域局部改造|The museum lists work in parts of the public areas. It usually closes on Mondays outside public holidays. Confirm access before going to Lingang.
c10534110|Check the galleries|闭馆通知|A closure notice appears alongside all-day park access. Check which indoor spaces are open before buying gallery tickets.
c124908212|Early close on 5 February|2027年2月5日|On 5 February 2027 the listing gives last admission at 5 pm and closing at 6 pm. Go earlier if you want to see the Mirror Hall in daylight.
c98472|ID and departure pier|实名购票凭证登船|Use the name on your identification when booking. Multiple boats use Shiliupu. Take your ID and follow your ticket for the pier, check-in and boarding times.
c92088|Exhibition work|展陈改造公告|The museum has announced work on the displays. Check the galleries and the New Year schedule before visiting.
c75616|New Year opening|2027年1月1日|The listing gives two separate opening periods on 31 December 2026. Visitors arriving between 5 pm and 9 pm may have to wait. Check evening entry conditions separately.
c130847455|Usually closed Tuesdays|周二 不开放|The East branch usually closes on Tuesdays. Extended hours are listed on open days through 3 January 2027. The museum on People’s Square follows a different calendar.
c140950753|Slope upgrades|雪道部分升级|Some ski runs are being upgraded. The listing closes sales for intermediate and advanced skiing four and a half hours before closing. Check the available runs and pass times.
c75624|Winter last admission|2027年1月31日|Through 31 January 2027 the listing gives last admission at 3.30 pm. Aim much earlier for the bus and water routes.
c91770|Closed 5–6 February|2027年2月5日-2027年2月6日 不开放|The Auto Museum lists a closure on 5 and 6 February 2027 and special opening on Monday 8 February. Check the exhibition schedule before travelling out to Jiading.
c76144|Winter entry hours|2027年2月28日|Through February 2027 the People’s Square branch normally closes on Mondays. Last entry is usually 3 pm, or 7 pm on Fridays and Saturdays. The 3 pm cutoff also applies on 5 and 6 February.
c149628236|Closed 5–6 January|2027年1月5日至6日闭园公告|The Jinshan theme park lists a closure on 5 and 6 January 2027. Check the park calendar separately from the hotel.
c87854|Two weekly closing days|周一,周五 不开放|The Postal Museum usually closes on both Mondays and Fridays. Holiday arrangements may differ.
c76153|Restricted church visits|每月首周五|The cathedral lists no general sightseeing on Mondays or Sundays. Saturday visits are limited to the morning. The first Friday morning of each month is also reserved.""")
 a.edit('c124908212','Keep the evening hours exception next to the timing link.',tip='Start with the changing exhibitions at 2777 Binjiang Avenue and return to the Mirror Hall as the light changes.')
 a.edit('c92088','The display notice is flagged separately. Include an approach outside the building.',tip='Start at the former Ohel Moshe Synagogue on Changyang Road. Allow time for the adjoining streets of Tilanqiao.')
 a.edit('c87854','Weekly closure appears under the calendar. The approach identifies the museum entrance.',tip='Use the Tiantong Road entrance at number 395 and go up to the second floor. Allow time to look at the old postal headquarters from the creek.')
 a.edit('c69572753','Public works are flagged separately. The screening needs its own check.',tip='Reserve before making the trip to Lingang. If you want to see a film in the dome, check whether you need a separate booking.')
 a.edit('c140950753','The slope upgrade and cutoffs are flagged separately.',tip='Choose a pass for your ability. Check the separate hours for snow play if part of your group plans to skip skiing.')

def hk():
 a=logged('hk',"""87|w19169|Cable car closed 12–15 January|The tourism board lists cable car maintenance from 12 to 15 January 2027. For Ngong Ping village and the Big Buddha, check bus service from Tung Chung.
167|w415394|Restricted access|The reserve requires a permit or an organised visit. Confirm a place on a guided visit before travelling to the marshes.
169|c81946|Visitor centre upgrades|Visitor centre galleries and some other facilities are closed for upgrades. Check the park notice and plan around the outdoor paths.
185|w549952|Energy Machine under repair|The museum lists emergency maintenance of the Energy Machine until further notice. Other galleries are open.
191|w1404653|Rose Garden works|The southwest corner, including the Rose Garden, is affected by construction expected to finish in 2028. Use the open paths towards Bird Lake.
442|w171457|Weekday age limit|The restaurant normally requires children to be at least seven for weekday seating. Ask about weekend, public holiday and private room options for younger diners.""")
 a.permits("""w70|Entry by registration|-|The monastery requires advance online registration. Take the confirmation email or booking number to the gate.
w4401200|Check evening fixtures|-|Check for a scheduled race at Happy Valley before planning an evening in the stands. Entry is for ages 18 and up.
t593132|Check race days|-|Choose a Sha Tin fixture and confirm special train service to Racecourse station. Admission is for ages 18 and up.""")
 a.remarks("""w415394|Bring binoculars for the hides. Ask the guide which ponds have the best viewing conditions on the day.
c81946|Follow the outdoor paths to the hides and look for the boardwalk among the mangroves.
w549952|Start with the weather exhibits. Check the day’s demonstration times when you arrive.
w1404653|Use the Nathan Road entrance and visit Bird Lake in daylight for the flamingos and waterbirds.
w70|Leave time for the white statue of Kwun Yam and follow the signs for visitor routes through the grounds.
w4401200|Take photo ID to the public entrance on Wong Nai Chung Road and leave time to find a place near the finish.
t593132|Bring photo ID and follow the signs from Racecourse station towards Grandstand II.""",'Separate the entry warning from directions and the visit itself.')
 a.legs2("""At the foot of the Big Buddha|Start in Ngong Ping village after arriving by bus or cable car. Check the cable car maintenance dates, including 12–15 January 2027. Climb the steps to the Buddha, then cross to Po Lin Monastery and check the serving times for vegetarian lunch.|w63 w76""")
if __name__=='__main__':
 for c in sys.argv[1:]:{'sh':sh,'hk':hk}[c]()
