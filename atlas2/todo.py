from finish import *
c=sys.argv[1];g=get_guide(c);d=all_rows(c)
start=int(sys.argv[2]) if len(sys.argv)>2 else 1;end=int(sys.argv[3]) if len(sys.argv)>3 else 300
flags=sys.argv[4] if len(sys.argv)>4 else 'f'
rows=candidates(c,d)
print(c,'ready',len(g),'total',len(rows),'need',len([a for a in rows[:300] if a['key'] not in g]),'cut',rows[min(299,len(rows)-1)]['base'])
for i,a in enumerate(rows,1):
 if i<start or i>end or a['key'] in g:continue
 line=[a['key'],(a.get('native') or a['name'])[:56]]
 if 'a' in flags:line.append(a['area'])
 if 'c' in flags:line.append('/'.join(a.get('cat') or [])[:36])
 if 'f' in flags:line.append(str(' '.join(a.get('foods',[])[:3]) if a.get('foods') else (' '.join(a.get('cat',[])[:2])+' '+(a.get('addr') or '')[:35]))[:50])
 if 's' in flags:line.append((a.get('addr') or '')[:57])
 if 'v' in flags:line.append(str(a['r'])+' '+str(a['v']))
 if 'p' in flags:line.append(str(i))
 print(*line)
