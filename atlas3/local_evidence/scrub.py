"""Strip public page boilerplate and stray review snippets from selected proof."""
import re,json
from pathlib import Path
def clean(d):
 if 'visitor_facts'not in d:return False
 extract=[];ended=False
 for v in d['visitor_facts']:
  if 'getyourguide.com' in d['url'] and re.match(r'You might also like|Customer reviews|Other tours|Top Attractions|Discover the wonder|^\d+ [A-Za-z]+ [Tt]ours',v,re.I):ended=True
  if ended and not re.match(r'Product ID: \d+ Activity provider:',v):continue
  if re.search(r'Verified booking|[A-Z] [A-Za-z]+ [–—]|[A-Z][a-z]+ \d+, 202[0-9]|\*\*\*[a-z]|Reviewed on|verified review|[0-9]{4}年[0-9]{1,2}月[0-9]{1,2}日.{1,5}已|旅客評論|202[0-9]年.{1,2}月.{1,2}日\s+[^買使]|有幫助|喜歡這個評價|\d+則評價\s+\S+[＊*]|客服信箱|已驗證訂單',v,re.I):continue
  if re.search(r'For any public class, please contact|TWD .{0,22}領取|早鳥行程|有惡意或不當|註冊成為|折扣券|優惠[0-9一二三四五六日]|優惠碼|折扣碼|優惠名額|專享優惠|簽賬|單一淨|訂購金額須滿|信用卡|推廣期|銀聯|專屬優惠|支付優惠|付款優惠|首購|^Contact us$|^聯繫我們$|^登入會員|遊客評價|^重要提醒.{0,15}領取',v,re.I):continue
  extract.append(v)
 changed=extract!=d['visitor_facts']
 if d.get('public_location_text'):
  present=d['public_location_text']
  d['public_location_text']=[v for v in present if re.search(r'^東涌新發展碼頭$|^Gold Dragon Industrial Centre Phase 2|^這個旅程將會帶你探索多個隱世漁村|^觀豚同時注重',v)]
  changed=changed or d['public_location_text']!=present
 d['visitor_facts']=extract
 return changed
if __name__=='__main__':
 for p in Path('evidence').glob('*/*.json'):
  d=json.loads(p.read_text())
  if clean(d):
   p.write_text(json.dumps(d,ensure_ascii=False,indent=2))
   print(p)
