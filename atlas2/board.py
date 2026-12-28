from rank import *
CATEGORIES={'L':'Landmarks & walks','H':'History & faith','A':'Art & museums','N':'Parks & nature','X':'Activities & shows','S':'Shops & markets','F':'Food','C':'Cafés & sweets','B':'Bars & nightlife'}
def reviewlist(city,rr,filename=None):
 namefile=filename or 'edits/'+city+'.seq'
 Path(namefile).write_text('\n'.join(x['key'] for x in rr)+'\n')
 dump('data/'+city+'_review.json',rr)
def peek(c,start=1,end=50,fields=''):
 rows={x['key']:x for x in load('data/'+c+'_review.json')}
 for i,k in enumerate(manual(c,'seq'),1):
  if not start<=i<=end:continue
  x=rows[k];n=x['name'];nt=x.get('native') or ''
  print(i,(nt+' '+n[:28] if nt and nt!=n else n)[:58],*(('<'+x['area']+'>',) if 'a' in fields else ()),('/'.join(x.get('cat') or [])[:28] if 'c' in fields else ''),(','.join(x.get('foods') or [])[:30] if 'f' in fields else ''),str(x.get('v')) if 'v' in fields else '',x['key'] if 'k' in fields else '')
if __name__=='__main__':
 if sys.argv[1]=='show':
  _,_,city,a,b,*f=sys.argv;peek(city,int(a),int(b),f[0] if f else '')
 else:
  for city in sys.argv[1:]:
   d=all_rows(city);dump('data/'+city+'_raw.json',d)
   rr=check(city,d)
   reviewlist(city,rr)
