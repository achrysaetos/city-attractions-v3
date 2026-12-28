from sh_official import *
if __name__=='__main__':
 known=json.load(open('desk/shweb.json'))
 follow=[u for u in us if u not in known]
 special=['https://www.sstm.org.cn/','https://www.snhm.org.cn/','https://www.sstm-sam.org.cn/','https://www.mapudong.com/en/','https://www.shanghaimuseum.net/mu/frontend/pg/en/service/visit-west','https://www.shanghaiacrobaticshow.com/','https://www.era-shanghai.com/','https://www.sjrm.org.cn/','https://www.cookinshanghai.com/','https://www.chinahighlights.com/shanghai/attraction/shanghai-museum.htm','https://www.chinadiscovery.com/shanghai/oriental-pearl-tower.html','https://www.shanghaik11.com/en/','https://www.bfcmall.com/','https://www.fosterandpartners.com/projects/bund-finance-center','https://www.swireproperties.com/en/portfolio/retail/mainland-china/hkri-taikoo-hui/','https://www.shanghaicircuit.com/','https://www.bicestervillage.com/en/','https://www.thebicestercollection.com/shanghai-village/en/']
 us2=list(dict.fromkeys([*follow,*special]))
 us2=[u for u in us2 if not u.startswith(('https://www.bicestervillage.com/','https://www.shanghai-museum.org/'))]
 with open('desk/next-web.list','w') as f:
  for u in us2:f.write(u+'\n')
 print(len(us2))
