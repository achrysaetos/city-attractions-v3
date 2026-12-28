from finish import *
def site(c):
 arr=load('data/'+c+'_final.json');d=all_rows(c)
 for a in arr:
  wgs=(a['lat'],a['lon'])
  v=[(z['key'],d[z['key']])for z in a['sources'] if d.get(z['key'],{}).get('lat')]
  if len(v)<2:continue
  dis=[(int(distance(wgs,(x['lat'],x['lon']))),k,x)for k,x in v];di,k,q=max(dis)
  if di< (105 if a['group']in 'FCBA' else 249):continue
  print(c,a['key'],a['group'],di,a['name'][:29],' | ',k,q['name'][:22],str(q.get('addr')or'')[:29])
if __name__=='__main__':
 for c in sys.argv[1:] or list(CITIES):site(c)

