from assist import *
def addpattern(c,apply):
 d=all_rows(c);rr=candidates(c,d,no_loc=True);trial=candidates(c,d)
 rows=[]
 for pat in manual(c,'patterns'):
  candidates_this=[x for x in rr if re.search(pat,x['name'],re.I)]
  if len(candidates_this)>1:
   print(pat[:17],'/'.join(k['key']+' '+k['name'][:11]for k in candidates_this[:5]));rows.append(' '.join(k['key'] for k in candidates_this))
 if apply:append(c,'chains',rows)
 new=candidates(c,d);print('score floor',new[299]['base'], 'to do',[a['key']for a in new[:300]if a['key']not in get_guide(c)])
 lost=set(x['key']for x in trial[:300])-{x['key']for x in new[:300]}
 lostold=lost&set(get_guide(c));print('lost known',','.join(get_guide(c)[k][1]for k in lostold))
 print('Lost P/E/R',set(get_picks(c)+manual(c,'extra')+[k for r in get_routes(c) for k in r['ids']])-{k['key']for k in new})
if __name__=='__main__':addpattern(sys.argv[1],len(sys.argv)>2)
