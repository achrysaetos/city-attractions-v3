from study import *
from difflib import SequenceMatcher
TRAD='臺北臺灣國宮龍貓園區眾萬門歡當藝術館廣場頭觀風橋陳餅豐樂車莊灣樓陸海鮮黃蘭餃湯麵雞東麥茶裏閣興陽湧蠔時蓮廟號歷園會鐵騎華輝樂街東倫號島記聖寶園興樹偉紅壽麗飯黃課堂滷蔥糕貓層房烏鄉館業埕廈樓體園投開銀熱遊鏡鮮檔廣林劍峰學書葉員雙臨萬寧陽棟舊懷錦漢馬煙區財長隨花進圓顏萬膠夜緣戲鳳豬經頂專應權新南總統媽靈療奧運縣園讀經誠號東聖燈義頂濱門廳劍會燒廣爐禪頭罐樓國時藝騎賣發別圖園體灣倉遺蹟寶貓療環歷級淺貴頭寶藝風滬場瀾堂蘇齋舖運頂務飯誰貓獅興廟龍隻叢門龜館寧鹽廟觀'
SIMP='台北台湾国宫龙猫园区众万门欢当艺术馆广场头观风桥陈饼丰乐车庄湾楼陆海鲜黄兰饺汤面鸡东麦茶里阁兴阳涌蚝时莲庙号历园会铁骑华辉乐街东伦号岛记圣宝园兴树伟红寿丽饭黄课堂卤葱糕猫层房乌乡馆业埕厦楼体园投开银热游镜鲜档广林剑峰学书叶员双临万宁阳栋旧怀锦汉马烟区财长随花进圆颜万胶夜缘戏凤猪经顶专应权新南总统妈灵疗奥运县园读经诚号东圣灯义顶滨门厅剑会烧广炉禅头罐楼国时艺骑卖发别图园体湾仓遗迹宝猫疗环历级浅贵头宝艺风沪场澜堂苏斋铺运顶务饭谁猫狮兴庙龙只丛门龟馆宁盐庙观'
assert len(TRAD)==len(SIMP)
TBL=str.maketrans(TRAD,SIMP)
def ntext(s):return norm(s).translate(TBL)
def trigrams(s):
 return set(s[i:i+3]for i in range(len(s)-2))
def city(c,base):
 arr=json.loads(Path(f'../../{base}/{c}.json').read_text())
 picks={}
 if base=='candidate':picks=Q(c).notes
 seeds=tsv(f'{c}.seeds.tsv')
 listing={};data=defaultdict(set)
 for a in arr:
  k=a['key']
  names=set(ntext(x)for x in (a['name'],a['native'],*a['alt'],*picks.get(k,[])[3:5]) if x and x!='-')
  listing[k]=(a,names)
  for n in names:
   for t in trigrams(n):data[t].add((k,n))
 out=[]
 for i,(g,en,aliases)in enumerate(seeds,1):
  possible=defaultdict(float)
  for orig in [en]+aliases.split('|'):
   s=ntext(orig)
   if len(s)<2:continue
   count=Counter(p for t in trigrams(s)for p in data[t])
   cand=[(k,n) for (k,n),v in count.most_common(85)if v>=max(1,len(s)//6)]
   if len(s)<4:cand=[(k,n)for k,(a,names) in listing.items()for n in names if s in n]
   for k,n in cand:
    if s==n:score=1.
    elif s in n:score=.70+.25*len(s)/len(n)
    elif n in s and len(n)>2:score=.68+.26*len(n)/len(s)
    else:score=.90*SequenceMatcher(None,s,n).ratio()
    if score>possible[k]:possible[k]=score
  candidates=sorted(possible,key=lambda k:(possible[k],listing[k][0]['v']),reverse=True)
  options=[]
  for k in candidates[:6]:
   score=possible[k]
   if score<.50 or score<possible[candidates[0]]-.22:continue
   a=listing[k][0]
   options.append(f"{k}{'*'if k in picks else ''} {a['name'][:41]} {a['r']}/{a['v']}{'+'if g in a['allowed'] else ''} {score:.2f}")
  out.append([i,en,*options])
 write(f'{c}.{base}.matches',out)
def printmatches(c,base,start=1,end=1000,m=2):
 for row in tsv(f'{c}.{base}.matches'):
  if start<=int(row[0])<=end:print(' '.join(row[:2])+': '+' | '.join(row[2:2+m]))
if __name__=='__main__':exec(sys.argv[1])
def compact(c,base='candidate',start=1,end=1000):
 for m in tsv(f'{c}.{base}.matches'):
  if start<=int(m[0])<=end:
   opts=[]
   for option in m[2:5]:
    fields=option.split()
    if float(fields[-1])<.68:continue
    opts.append(fields[0]+' '+' '.join(fields[1:-2])[:24]+' '+fields[-2])
   print(m[0],m[1][:25],'|'.join(opts))
