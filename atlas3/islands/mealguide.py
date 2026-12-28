from intelligence import *
def excerpt(c,k):
 d=docmap(c)
 if k not in d:return ''
 u=d[k];m,b=fetch(u)
 if not b:return ''
 s=textbody(tree(b))
 if k.startswith('m') and k[1:].isdigit():
  s=s.split('people love this place')[-1].split('Featured in:')[0].split('Facilities & Services')[0]
 return ' '.join(s.split()).strip()
if __name__=='__main__':
 c,*keys=sys.argv[1:]
 for k in keys:
  s=excerpt(c,k)
  a=int(os.getenv('A',0)); b=int(os.getenv('L',380))
  print(k,s[a:a+b])
