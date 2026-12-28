from decide import *
def clip(c,rows):
 data={o["key"]:z for z in pool(c) for o in z["obs"]}|{z["key"]:z for z in pool(c)}
 for ln in rows.splitlines():
  if not ln or ln.startswith('#'):continue
  key,cat,name,description=ln.split('|')
  x=data[key]
  ds=[z for z in x['obs'] if z['key']==key]
  if not ds:ds=x['obs']
  u=ds[0]['url'];date=today()
  for fn in ['desk/detail-'+c+'.json','desk/fdetail-'+c+'.json','desk/fstats-'+c+'.json']:
   if not Path(fn).exists():continue
   z=json.load(open(fn)).get(key)
   if z and z.get('url'):u=z['url'];date=z['date'];break
  else:print('Check exact source',key,u)
  append(c,'|'.join([cat,name,u,description,x["key"]]),date)
if __name__=='__main__':clip(sys.argv[1],sys.stdin.read())
