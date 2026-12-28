# Single municipal feature combining 32 contributor sections in the captured version.
# Select separately per section, preserving order. X denotes a duplicate, own business, private,
# non-city, unanchored or indeterminate stop. Use only the names, discarding captions.
def local532():
 groups=article(532).xpath('//*[@class="item_list_area"]')
 masks=[
 'AFRRAFFFAS','RFRRRFFRFX','ASFFFSFR','EFFRFRFFAF','RXFAXFSX',
 'XRXRRRRREF','FRFXAARRES','FRFXSEFRS','FFFFFSFREF','FFXFFF',
 'FFFX XFFXF','SRSSA','FFFAFARS','FSSSS FSSF','SSSASF',
 'REFFFFEFS','XFFFRFSRXF','XFA XFEAFF','XSRRFFSR','XFE XERX',
 'RSSFFFF','ESS ES RFF','FXF XEX','XXESAFX','FRFFF',
 'RRFR','EFFFFA','FXF','FRRFR','FFFFFFF',
 'FFR FRRRX','FXRSFFRXFF RFA XX FFXRR RR R XFEFFRR XXFRXX RFRX SRXRRFSXEF']
 labels=[];c=[];seen=set()
 assert len(groups)==len(masks)
 for g,(group,mask) in enumerate(zip(groups,masks),1):
  els=group.xpath('.//*[@class="item_list"]')
  mask=mask.replace(' ','')
  assert len(els)==len(mask),(g,len(els),len(mask))
  for j,(el,code)in enumerate(zip(els,mask),1):
   if code=='X':continue
   n=re.sub(r'^#\d+ ','',string(el))
   n=n.split(' 「')[0]
   if g in (3,4,5,31):
    n=' '.join(n.split(' ')[:2]) if (g,j) in {(4,4),(4,10),(5,3)}else n.split(' ')[0]
   n={(14,6):'幸福堂',(16,6):'Walder',(18,7):'梅小路公園',(22,5):'先斗町公園',(32,30):'阿闍梨餅本舗 満月',(32,45):'亀屋陸奥',(32,47):'京都タワー'}.get((g,j),n)
   if norm(n)in seen:continue
   seen.add(norm(n));labels.append(n);c.append(code)
   if (g,j)==(16,6):labels.append('生祥児童公園');c.append('S')
   if (g,j)==(13,4):labels[-1]='京都一周トレイル';labels.append('鞍馬温泉');c.append('E')
 locs={'グリル＆カフェ 猫町':'左京区','花m':'左京区','和〇輪':'京都市','幸福堂':'金つば','嵐山サイクリングロード':'京都市側','恵文社':'一乗寺','吉田屋':'エスプレッソ珈琲','大黒ラーメン':'伏見','フレンドフーズ':'北山','髙島屋':'京都','小川珈琲 本店':'京都本店','御手洗祭（下鴨神社）':'下鴨神社','大江能楽堂':'京都','梅園':'京都市、支店未指定'}
 G(532,''.join(c),labels,loc=[locs.get(n,'') for n in labels],lang='ja',by='京都館編集チーム and local contributors',take='One My Local Guide Kyoto compilation. Named visitor stops across all 32 visible selections. Omits duplicates, contributor businesses, routine services, unspecified events, lodging, uncertain sites and out-of-city stops.',note='The older title says 20 contributors. The captured article contains 32 sections with brief caption-level leads. Many names lack addresses. Verify branch and status before matching. No separate vote for individual contributors.')
local532()
