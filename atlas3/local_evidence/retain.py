"""Leave relevant public facts, labels and URLs. Do not retain page bodies or customer reviews."""
import json,re
from pathlib import Path
for f in sorted(Path('public').glob('*.json')):
 d=json.loads(f.read_text())
 u=d['url']
 if 'place_references' in d:
  d.pop('place_references')
  if '深圳按摩-按摩推介-小費/' in u:
   d['premises_facts']=['湯崎.湯泉生活TENZ — 廣東省深圳市福田區國花路港城華庭裙樓一層至五層','Klook describes 水立方 as an earlier name.','阿奇拉湯泉生活 — 深圳市南山區桃園路田夏金牛廣場AB座2-3樓']
  if 'tenz-tangquan-life' in u:d['premises_facts']=['The article gives walking directions from Futian Port to Tenz.']
 if 'links'in d:
  d['links']={h:s for h,s in d['links'].items() if re.search(r'shen.?zhen|深圳|湯崎|福田|華強北|南山|K[Pp].?FUN|DX.PARK|阿奇拉|天?河|Food|購物|huaqian|tenz|aqila|shangsha|luohu|taoyuan|zh-hk/product/[0-9]+|[0-9]+-hop-dx|geocentric park|羅湖|東港城|spas?|港城華庭',h+' '+s,re.I) and not re.search('/hotel[s]?/|/china-high-speed-rail/|[?]token|@|/blog/city/(?!shenzhen)',h)}
  if 'klook.com' in u:d['links']={h:s for h,s in d['links'].items() if h.startswith('https://www.klook.com/zh-HK/') or 'activity/'in h}
 if 'target_refs'in d:
  d['target_refs']={h:s for h,s in d['target_refs'].items() if not re.search(r'/hotel[s]?/|/city/nantou|/china-high-speed-rail/|\bProfile\b|/profile/|\?token|@',h+s,re.I) and (re.search(r'getyourguide.com/shenzhen|/zh-HK/(?:activity|blog)/|/shenzhen-',h) or re.search(r'湯崎|東港城|福田|深圳|Shenzhen',s,re.I))}
 if 'activity_fields'in d:
  d['activity_fields']=[s for s in d['activity_fields']if (len(s)<210 and not re.search(r'from \$|wishlist|more things|Hungarian',s,re.I)) and re.search(r'Meeting point|pickup|Activity provider|itinerary|tours?|drone|driverless|private|duration|robotaxi|option|Kempinski|Talent Park|technology|autonomous',s,re.I)]
 if 'meeting_terms'in d:d['meeting_terms']=[s for s in d['meeting_terms'] if not re.search('hours? •',s)]
 if 'cards'in d:
  d['cards']={h:s for h,s in d['cards'].items()if ('/zh-HK/activity' in h or '/zh-HK/destination/p' in h) and not re.search(r'staycation|hotels?|transfer|酒店住宿|巴士|包車',s+h,re.I)}
 if 'single_card_notes'in d:d['single_card_notes']={h:s for h,s in d['single_card_notes'].items() if not re.search(r'住宿優惠|住宿套餐|transfer|Staycation|巴士|專車|包車',s+h,re.I)}
 if 'facts'in d:d['facts']=[tx for tx in d['facts'] if len(tx)<155 and not re.search(r'免責|使用細則|熱門內容|聯繫我們|使用優惠碼|如何使用憑證使用|取得協助|其他Spa|玩樂體驗 飲飲食食|\+\d{2} \d{4}',tx)]
 if 'place_notes'in d:d['place_notes']=[tx for tx in d['place_notes'] if len(tx)<139 and not re.search(r'Contact us|©|Save to wishlist|加入我的最愛|聯繫我們',tx)]
 f.write_text(json.dumps(d,ensure_ascii=False,indent=2))
