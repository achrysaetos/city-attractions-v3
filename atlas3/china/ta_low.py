from ta_study import *
import ta_records as ta
joint={'t10483080':'c10558635','t26247580':'c80146','t16894652':'c131504736','t12218682':'w1482746','t12669876':'w10115471','t23159781':'c76151','t3318824':'c52221623'}
kind={'c58':'Theatres and concerts','c56':'Fun and games','c47':'Sights and landmarks','c40':'Spas and wellness','c41':'Classes and workshops','c47-t34':'Specialist sights','c56-t272':'Paint and pottery workshops'}
if __name__=='__main__':
 for c,(cid,_) in suffix.items():
  unknown=list(z for z in rows(c) if not z['existing'] or z['existing']=='-')
  for src,x in json.load(open('desk/tastudy.json')).items():
   if '-g'+cid not in src:continue
   if x.get('failed'):continue
   ta.links=lambda _:x
   unknown+=list(ta.getrecords('c41',src)['items'].values())
  src=Path(c+'.add.json')
  data=json.loads(src.read_text())
  seen={z['key'] for z in data}|{o['key'] for p in pool(c,'screen') for o in p['obs']}
  for z in unknown:
   k=z['key']
   if not k.startswith('t') or not z.get('v') or k in seen:continue
   ct=kind.get(z['label'],'Visitor activity')
   if k in joint:ct={'t16894652':'Shopping centre','t10483080':'Waterfront','t26247580':'Historic site','t12218682':'Cocktail bar','t12669876':'Live music','t23159781':'Parks','t3318824':'Shopping centre'}[k]
   data.append(dict(key=k,joint=joint.get(k,k),name=z['name'],addr='',r=z['r'],v=z['v'],url=z['url'],date=z['date'],listpage=z['listpage'],kind='s',cat=[ct],lat=None,lon=None))
   seen.add(k)
   print(c,k,z['v'],z['name'][:22])
  src.write_text(json.dumps(data,ensure_ascii=False,indent=1))
