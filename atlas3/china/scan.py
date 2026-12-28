from decide import *
def dump(c,keys,n=96,a=16):
 d=json.load(open(f'desk/detail-{c}.json'))
 if keys.startswith('@'):keys=[x['key'] for x in names(c,keys[1:]) if x['key'] in d]
 elif keys:keys=keys.split()
 else:keys=list(d)
 for k in keys:
  if k not in d:continue
  v=d[k]
  print(k,v.get('native',''),v.get('notice') or v.get('error') or v.get('status','')[:a],'|',','.join(v.get('terms',[]))[:n])
if __name__=='__main__':
 dump(sys.argv[1],sys.argv[2],*[int(a) for a in sys.argv[3:]])
