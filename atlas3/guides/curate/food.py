# Nomfluence. Use the named recommendation headings and the individual shop in each featured dish or style.
def raheads(n,parts='',strip=''):
 a=article(n);z=[string(z)for z in a.xpath('//article//div[contains(@class,"prose ")]//h2|//article//div[contains(@class,"prose ")]//h3')]
 result=[]
 for j in ids(parts) if parts else [str(i+1)for i in range(len(z))]:
  s=z[int(j)-1]
  if not s:continue
  if strip:s=re.split(strip,s)[0].strip()
  result.append(s)
 return result
def ra(n,parts='',strip='',**kw):G(n,'F',raheads(n,parts,strip),**kw)
G(74,'F','Lai Lai Xiao Long|Man Man Tang Bao|Cejerdary|Ren He Guan|Cheng Long Hang|Fu 1015|Fu 1088|Kong Yi Ji|Hong Yu Fang|Shu Cai Ji|Da Hu Chun|Dong Tai Xiang|Jian Guo 328|Rongjia Noodles Soup|Wei Xiang Zhai|Yi Gui He|San Lin Tang|Pancake House|Taoyuan Village|Xiao Yang Zhou|Er Guang|Rui Fu Yuan|Fu 1039|Old Jesse|A Yue Bao|Xiao Ping Restaurant|Le Patio La Famille',take='Named venues in the dish recommendations, including the linked Zhejiang restaurant')
ra(88,'1-19 21-22',' - ')
G(112,'F','Wei Xiang Zhai|Dong Tai Xiang|Jianguo 328|Ren He Guan|Cejerdary|Rongjia Noodles Soup|Ding Te Le|Yu Du Lao Wei|Yi Gui He|San Lin Tang|Da Chang Mian|Haling Noodles|Jing Mei Wuxi|TAN Sichuan Cuisine|Liu Tang Men',take='Named noodle shops including alternative addresses. A repeated shop counts once.')
G(129,'F'*16+'A'+'F','Lai Lai Xiao Long (莱莱小笼)|Jia Jia Tang Bao (佳家汤包)|Man Man Tang Bao (曼曼汤包)|Lin Long Fang (麟笼坊)|Fuchun Xiao Long Bao (富春小笼馆)|Fumai Baozi (上海富麥包子·吴苑)|Nanxiang Mantou Dian (南翔馒头店)|Din Tai Fung (鼎泰丰)|Paradise Dynasty (乐忻皇朝)|Shan Shan (珊珊小笼馆)|Lao Sheng Chang (老盛昌汤包)|Lao Sheng Xing (老盛兴汤包馆)|Wan Shou Zhai (万寿斋)|Lai Lai Xiao Long (莱莱小笼)|Jia Jia Tang Bao (佳家汤包)|Lin Long Fang (麟笼坊)|Nanxiang Town (南翔镇)|Guyi Garden restaurant (上海古猗园餐厅)',loc={1:'Huangpu · Tianjin Road',2:'127 Huanghe Road',4:'Zhapu Road',6:'Yanping Road',7:'Yu Gardens',13:'Hongkou',14:'Jing’an',15:'Liyuan Road',16:'Second shop · street name conflict',18:'218 Huyi Gong Road 沪宜公路218号'},note='Distinguishes 127 and 90 Huanghe Road. The second Lin Long Fang shop needs verification because the text and link give different street names.')
G(146,'F',[z.split(' @ ')[-1]for z in raheads(146,'1-7')],note='One explicitly closed shop excluded.')
ra(326)
ra(329,strip=r' \(')
ra(332,'3-19',loc={i:'The Bund'for i in range(1,18)})
G(336,'F','Pei Jie|Hong Jie|Lao Men Kuang|Loushang Hotpot|Holy Good Canteen|Maolago|Baheli|Yan Gege|Yeah Twenty-Three|Coconut Taste',take='Specific restaurant recommendations by regional style')
ra(342,'2-12',note='EPIC is marked closed in June 2026 in this article and is excluded.')
ra(346,strip=' - ')
ra(349,'2-4 6-19')
G(352,'F',raheads(352,'3-4')+['Fu 1088','Fu 1015','Fu 1039']+raheads(352,'6-11'),note='The Fu restaurants are separate addresses.')
ra(358,'1-13 15-18',strip=': | - ',add='Ziwulu Zhangji',addtypes='F')
ra(364,'1-4 6-8',note='Explicitly closed shop excluded.')
ra(368,'2-11 13-15')
ra(377,'2-4')
G(382,'F','Cheng Long Hang 成隆行|Kong Yi Ji 孔乙己|Wang Bao He 王宝和酒家|Ren He Guan|Cejerdary 蟹家大院|Lai Lai Xiao Long',note='Excludes the Yangcheng Lake excursion.')
ra(386,'2-5')
ra(389,'4-7')
ra(391,'1 2 5',note='Two explicitly closed venues excluded. Fast-food chains without a selected branch excluded.')
ra(395)
ra(399)
ra(402,'2-5',loc={3:'328 Xikang Lu, Jing’an'},note='The Dalian Lu flagship described in an earlier version closed. The writer identifies the other branch separately.',add="Wang Ji Old Shanghai 王记老上海葱油饼|Li's 李向阳葱油饼",addtypes='F')
ra(404,'2-9',loc={j:'Ruijin Lu'for j in range(1,9)})
ra(406)
omit('408','Sponsored by The Bund Finance Center.')
