"""Look for direct warnings about visit access or review-linked offers in public destination listings.
Record flags for human-readable triage only, never comments or claimant details. A lack of words on a page does not verify authenticity."""
from public import *
from spotboth import extract
from qc import Q
caution={'offer':r'\b(?:giv(?:e|en|ing)|offer|show|post|leave|writing|write|ask(?:s|ed|ing)?)\b[^.]{0,29}(?:review|5 ?star|rating)[^.\n]{0,34}(?:gift|free|bonus|discount|extra|prize|[0-9]+%|reward|scoop)|(?:free|bonus|gift|discount|reward)[^.]{0,33}(?:review|5[\s-]?star|rating)|(?:reviews?|5[\s-]?stars?|rating)[^.]{0,33}(?:gift|discount|reward|free|scoop)|打卡送|好評送|(?:五星|評論|評價|口コミ).{0,8}(?:送|免費|割引|サービス|加料|打折|折扣|多送)|(?:免費|贈送|無料|プレゼント).{0,8}(?:五星|好評|口コミ)',
'request':r'(?:asked|ask|told|forced|requested|want|pressure|push|insist|obliged)[^.]{0,30}(?:review|5 ?star|rating)|(?:星5|五つ星|5星|五星).{0,7}(?:評論|好評|評價|口コミ)|(?:評論|評價|好評).{0,8}(?:五星|五顆星)',
'closed':r'permanently closed|shut down|closed for renovation|\bnow closed\b|歇業|永久停業|閉業|閉店しました',
'moved':r'moved to |relocated to |new location|moved shop|at a different location|間違った場所|已搬|搬遷|新址|已遷'}
def screen(t):
 page=clean(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg or ancestor::noscript)]')))
 label=clean(' '.join(t.xpath('//title/text()')))
 check=extract(t)['row']if t.xpath('//link[contains(@href, "wanderlog.com/place/")]')else detail(t).get('record',{})
 signals={}
 for name,pat in caution.items():
  found=re.findall(pat,page,re.I)
  if found:signals[name]=len(set(a.lower()for a in found))
 return dict(title=label[:115],flags=signals,length=len(page),card=check)
def run(cities):
 client=Client(7.3)
 for c in cities:
  a=Q(c)
  for k,notes in a.notes.items():
   item=a.d[k];q=primary(item['obs'])
   if q['r']<4.95 or q['key'][0]not in'wd':continue
   path=root/f"raw/verify/{c}-{q['key']}-check.json"
   data=client.get(q['url'],path,screen)
   print(c,k,notes[3],data.get('title','')[:36],data.get('length'),data.get('flags'),flush=True)
if __name__=='__main__':run(sys.argv[1:])
