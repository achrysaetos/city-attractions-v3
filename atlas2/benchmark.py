from finish import *
labels=dict(sh='French|Tianzifang|Marriage|propaganda|yuyuan|Qibao|Longhua|1933|Long Museum|Jin Mao|Rockbund|Zhujiajiao|M50|Shikumen|Xintiandi|City God|Huaihai|West Bund',ty='Tsukiji|government|Imperial Palace|Yoyogi|Tokyo Station|Rikugien|Ameyoko|Toyosu|Kabukicho tower|Shibuya scramble|Tsukishima|Yanaka|Hie Shrine',ky='Kyoto Station|Nishiki|Yasaka|Gion|Toji|Sannenzaka|Ninenzaka|Nishi Hongan|Kifune|Kurama|Otagi|Imperial Palace|Arashiyama|Gyoen',os='Kuromon|Umeda|Shinsekai|Tsutenkaku|Nipponbashi|Tenjinbashi|Dotonbori|Shinsaibashi|Abeno|Harukas|Asahi|Castle|Namba Park|Okonomiyaki',sz='OCT|Sea World|Dongmen|Huaqiang|Dafen|Window|Nantou|Gankeng|Shenzhen Bay|Civic|Ping An|Lianhua|Nanshan Park|Futian Mangrove|UpperHills|Yantian',bj='Temple|Forbidden City|Chairman|Tiananmen|798|summer palace|Beihai|Houhai|Wangfujing|Drum Tower|great wall|Qianmen|Sanlitun',tw='Taroko|Night Market|Sun Moon|Alishan|Ximen|Taipei 101|Kenting|Shilin|Jiufen|Beitou|Park|Yehliu|Fo Guang|Yangming|Cingjing|Maokong|Dihua',hk='Star Ferry|Tai O|Tian Tan Buddha|Peak|Temple Street|Ladies|Po Lin|Ngong|Lan Kwai|Mid-Levels|Stanley|Repulse|Nathan|Times Square',sg='Little India|Chinatown|Peranakan|Haji|Maxwell|Haw Par|Night Safari|Raffles|Kampong|Clarke|Sentosa|Sands|Jewel|Lau Pa|Hawker|Flyer|River Wonders')
def review(c,check=False):
 d=load('data/'+c+'_final.json')
 if check:
  pool=all_rows(c);rr=candidates(c,pool);idx={x['key']:i for i,x in enumerate(rr,1)}
 t=[]
 for n in labels[c].split('|'):
  if any(n.lower()in x['name'].lower() for x in d):continue
  if not check:t.append(n);continue
  xx=sorted((x for x in pool.values()if n.lower()in x['name'].lower()),key=get_score,reverse=True)
  print(c,n,'|',' / '.join(str(idx.get(k['key'],'-'))+' '+k['key']+' '+k['name'][:21]+' '+str(k['r'])+'/'+str(k['v'])for k in xx[:3]))
 if t:print(c,t)
for c in sys.argv[1:] or CITIES:review(c.lstrip('+'),c.startswith('+'))
