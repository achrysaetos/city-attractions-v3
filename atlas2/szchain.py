from rank import *
def brand(s):
 s=unicodedata.normalize('NFKC',s).lower().strip().replace('•','·')
 t=re.split(r'[(·]|深圳市',s)[0].strip()
 for k in ['海底捞','木屋烧烤','潮汕牛肉火锅','八合里','尊宝','gaga','萨莉亚','小龙坎','奈雪','大渔铁板烧','喜茶','真功夫','东方饺子王','西贝莜面村','探鱼','红荔村','茶颜','绿茶餐厅','客语','愿者上钩','太二','一点点','1点点','老乡鸡','点都德','陶陶居','新梅园','悦得闲','港式茶餐厅','面点王','79号渔船','湊湊','东海酒家','炳胜','吉野家','云海肴','椰子鸡','原味主张','润园四季','寿司郎','外婆家','和府捞面','大快活','炭舍','乐凯撒','天虹','老碗会','汉拿山','凑凑','蛙来哒']:
  if s.startswith(k):t=k;break
 return t or s
skip='麦当劳|肯德基|必胜客|汉堡王|星巴克|赛百味|达美乐|德克士|DQ冰淇淋|棒约翰|哈根达斯|华莱士|吉野家|萨莉亚'
def szchain(c='sz'):
 d=all_rows(c);members=defaultdict(list);drop=[]
 for x in rated([z for z in d.values() if z['key'][0]=='c' and z['kind']=='r' and qualifies(z,c)]):
  n=x.get('native') or x['name']
  if re.search(skip,n,re.I):
   drop.append(x['key']);continue
  members[brand(n)].append(x['key'])
 if c=='sz':members['海底捞'].append('t4964616')
 p=Path('edits/'+c+'.chains');q=p.read_text().split('# auto\n')[0].strip() if p.exists() else ''
 p.write_text(q+'\n# auto\n'+'\n'.join(' '.join(g) for g in members.values() if len(g)>1)+'\n')
 p=Path('edits/'+c+'.exclude');q=p.read_text().split('# auto\n')[0].strip() if p.exists() else ''
 p.write_text(q+'\n# auto\n'+' '.join(drop)+'|Standard fast-food branches\n')
 print(len(drop),len(members))
 print(' | '.join(f'{k} {len(v)}' for k,v in members.items() if len(v)>1))
 check(c,d)
if __name__=='__main__':szchain()
