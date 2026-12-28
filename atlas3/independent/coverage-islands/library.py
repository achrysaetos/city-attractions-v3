from pathlib import Path
import sys,collections,os,csv,glob,itertools,gzip,urllib.parse
base=Path(__file__).resolve().parent
root=base.parents[1]
sys.path.insert(0,str(root))
from common.rule import *
cc='sg hk tw'.split()
rows={c:read(root/f'candidate/{c}.json') for c in cc}
ca={c:{r['key']:r for r in rows[c]} for c in cc}
fin={c:{r['key']:r for r in read(root/f'final/{c}.json')['rows']} for c in cc}
why={c:{}for c in cc}
for c in cc:
 for file in [f'islands/{c}.reject.tsv',f'staging/{c}.reject.tsv',f'staging/{c}.drop.tsv',f'staging/{c}.why.tsv',f'independent/islands/{c}.flags.tsv']:
  for a in tsv(root/file):
   for k in a[0].split():
    why[c][k]=a[-1]
def show(c,x):
 return ' '.join(map(str,[x['key'],x['g'],x['state'][:1],''.join(x['allowed']) or '-',x['name'][:56],x['r'],x['v'],('/'.join([str(i['v']) for i in x['obs'][1:]]))[:15],x.get('area',''),why[c].get(x['key'],'')[:66]]))
def printcandidate(c,pat,include=False):
 for x in rows[c]:
  if not include and x['key'] in fin[c]:continue
  if re.search(pat,x['name']+' '+x['native']+' '+' '.join(x['alt']),re.I):print(show(c,x))
def save(path,HEAD,rows):
 with (base/path).open('w',encoding='utf-8',newline='')as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n')
  w.writerow(HEAD)
  for r in rows:
   assert len(r)==len(HEAD)
   w.writerow(r)
def aliases(c):
 return {u['key']:r['key'] for r in rows[c] for u in r['obs']}
def diff(x,y):
 return math.hypot((x['lat']-y['lat'])*111200,(x['lon']-y['lon'])*111200*math.cos(x['lat']*math.pi/180))
queries={
'sg':r'little india|kamp[uo]ng g[le]l?[aue]m|kampong glam|joo chiat|katong|keong saik|tiong bahru|emerald hill|tian tian|tong ah|ya kun|yakun|old chang kee|laksa|jumbo|chatterbox|burnt ends|hawker chan|chin mee chin|mellben|kaya toast|kueh|kuih|raffles.*bar|long bar|bebe|thow kwang|lim chee guan|bee cheng hiang|eu yan sang|tan soon mui|booksactually|intan|peranakan|hainanese|nasi lemak|roti prata|chicken rice|海南鸡饭|328加东|吐司|亚坤|加东|小印度|甘榜格南',
'hk':r'sham shui po|深水[埗埠]|jordan|佐敦|yau ma tei|油麻地|temple street|廟街|庙街|wan chai|灣仔|湾仔|hollywood road|古董|荷李活|cat street|摩羅|摩罗|graham street|sheung wan|上環|上环|stanley market|赤柱市場|赤柱市场|ladies.{0,3} market|女人街|yuen po|園圃|园圃|kowloon city|九龍城|九龙城|tai hang|大坑|soho|tai cheong|泰昌|kau kee|九记|九記|roast goose|燒鵝|烧鹅|yat lok|一樂|一乐|australia dairy|澳洲牛奶|mak.s|麥|麦|wonton|雲吞|云吞|hing kee|joy hing|再興|再兴|lin heung|蓮香|莲香|luk yu|陸羽|陆羽|lan fong yuen|蘭芳園|兰芳园|black milk tea|pineapple bun|kam wah|金華|金华|yee shun|義順|义顺|mak man|claypot|煲仔|kwan kee|坤記|坤记|wing on|永安|g.o.d.|住好啲|lockcha|樂茶|乐茶|kowloon soy|kee wah|奇華|奇华|koon chun|冠珍|milk tea|奶茶|餅家|饼家|tea house|teahouse|冰室|茶餐廳|茶餐厅|茶莊|茶庄|醬園|酱园|fishball|魚蛋|鱼蛋|pudding|egg waffle|雞蛋仔|鸡蛋仔',
'tw':r'chia te|佳德|shin yeh|欣葉|欣叶|ay-?chung|阿宗|xiao lian|fuhang|fu hang|阜杭|jin feng|金峰|yong ?kang beef|永康牛|lao shi|addiction|上引|chuan yuan|yong[ -]?he|永和|lin dong fang|林東芳|林东芳|snow king|雪王|hangzhou|杭州|ice monster|林茂森|lin mao|茶行|鳳梨|凤梨|餅家|饼家|pineapple|老店|糕餅|滷肉|滷味|肉圓|鹹酥|蔥餅|胡椒餅|小籠|包子|豆漿|豆花|豆腐|刨冰|冰店|芒果|牛肉|麵線|茶莊|茶庄|書店|書局|餃子|文具|傳統|dihua|dadaocheng|braised pork|soy milk|beef noodle|bubble tea|stinky tofu|shaved ice|pepper bun|scallion pancake|doughnut|tea shop|dumpling|taiwanese cuisine|pork rice|mango ice|hot spring egg|mochi|tea house|teahouse|sesame|xiao long'
}
if __name__=='__main__':
 for c in cc:
  print(c)
  printcandidate(c,queries[c])
