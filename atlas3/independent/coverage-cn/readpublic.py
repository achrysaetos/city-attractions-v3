"""Targeted reads of public city and venue pages. No redirected or restricted paths."""
from pathlib import Path
import httpx, re,time,json,sys,urllib.robotparser as robots
from urllib.parse import urlsplit,urljoin
from datetime import datetime,timezone
from lxml import html
here=Path(__file__).resolve().parent
allowed={'www.zotter.at','www.smartshanghai.com','www.amazingshenzhen.com.cn','www.tuniu.com','map.baidu.com','www.amap.com','map.qq.com','travel.tuniu.com','www.meet99.com'}
allowed.update({'www.happycow.net','www.hk01.com','www.liubiju.com.cn','www.jfdaily.com','www.thatsmags.com','zh.wikipedia.org','www.zotter.cn'})
now=lambda:datetime.now(timezone.utc).isoformat(timespec='seconds')
history=here/'availability.tsv'
ua='AtlasReview/1.0 (public visitor information verification)'
def fetch(url):
 host=urlsplit(url).netloc
 assert host in allowed and url.startswith('https://') and not re.search(r'\s',url)
 rule=urlsplit(url).path=='/robots.txt'
 cfg=here/(host+'.robots.txt')
 old=history.read_text().splitlines()if history.is_file() else []
 for line in reversed(old):
  t,h,u,s=line.split('\t')[:4]
  if h!=host:continue
  if s in ['401','403','429','451','CHALLENGE']:return
  wait=7+datetime.fromisoformat(t).timestamp()-time.time()
  if wait>0:time.sleep(wait)
  break
 if not rule:
  absent=any(ln.split('\t')[1:4]==[host,'https://'+host+'/robots.txt','404']for ln in old)
  if not cfg.exists() and not absent:return
  rb=robots.RobotFileParser()
  rb.parse(cfg.read_text().splitlines()if cfg.exists()else[])
  if not all(rb.can_fetch(bot,url)for bot in [ua,'*','ChatGPT-User','GPTBot']):print(host,'disallowed');return
 stamp=now()
 try:r=httpx.get(url,timeout=18,follow_redirects=False,headers={'User-Agent':ua,'Accept':'text/plain'if rule else'text/html'})
 except Exception as e:
  with history.open('a')as f:print(stamp,host,url,'ERROR',0,sep='\t',file=f)
  print(host,repr(e));return
 s=str(r.status_code)
 text=r.text
 if text.count('\ufffd')>25:text=r.content.decode('gb18030','replace')
 if s=='200' and re.search(r'验证码|验证登录|访问验证|登录后查看|拒绝访问|captcha|access denied|robot check|too many requests|just a moment',text[:500],re.I):s='CHALLENGE'
 with history.open('a')as f:print(stamp,host,url,s,len(r.content),sep='\t',file=f)
 print(url,s,len(r.content),flush=True)
 if s!='200':return
 if rule:
  print(' '.join(text.split())[:330])
  if ('user-agent:' in text.lower() and '<html'not in text.lower()):cfg.write_text(text)
  return
 tree=html.fromstring(text)
 for e in tree.xpath('//script|//style|//noscript|//form|//iframe|//footer|//svg'):e.drop_tree()
 v=' '.join(tree.text_content().split())
 print(v[:210],flush=True)
 if host=='www.happycow.net':
  print('Links',[(e.get('href','')[:80],e.text_content().strip()[:70])for e in tree.xpath('//a[contains(@href,"/reviews/")]')if len(e.text_content())>=2][:6])
  print('Reviews',[v[max(0,m.start()-60):m.end()+10]for m in re.finditer(r'\d+ [Rr]eviews',v)if int(m.group(0).split()[0])>=75][:10],flush=True)
  print('Sample',v[450:815])
 for m in list(re.finditer('卓悅匯|客語|海雅|盐焗|南小街|销售网络|零售|門店|分店|Donghu Park|East Lake Park|Reservoir Dam|Huguang Tower|Fashion Cent(?:re|er)|factory|cotton mill|shanghai branch|杨树浦路|十七棉|紡織|纺织|购物|奥特莱斯|国际时尚|國際時尚|商场|宝山|寶山|民間藝術|六必居|朝内南小街|清真寺|蓝印花布|Changle|常设展|常設展',v,re.I))[:12]:print(v[max(0,m.start()-40):m.end()+85])
 if re.search(r'安全验证|访问验证|请验证|人机验证|登录后查看|访问受限',v):
  with history.open('a') as f:print(stamp,host,url,'CHALLENGE',0,sep='\t',file=f)
  return
 return tree,v
if __name__=='__main__':
 for arg in sys.argv[1:]:
  task=arg if arg.startswith('https:') else f'https://{arg}/robots.txt'
  q=fetch(task)
  if not q:continue
  tree,v=q
  print([(''.join(e.text_content().split())[:20],e.get('href','')[:91])for e in tree.xpath('//a[@href]') if re.search(r'门店|直销|分店|销售|寶山|宝山|民艺|民藝|民间艺术|清真寺|深圳伊斯兰|上棉|六必居|朝内南小街|清真寺|蓝印花布|Changle|时尚中心|大觉寺',e.text_content())][:16])
