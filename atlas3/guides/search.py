from outline import *
import base64
def suggestions():
 out=[]
 seen=set()
 for k in idlist(pub='WB'):
  d=article(k)
  for z in d.xpath('//h2/a[@href]'):
   u=z.get('href')
   if hostname(u)=='www.bing.com'and 'ck/a'in u:
    code=U.parse_qs(U.urlsplit(u).query).get('u',[''])[0]
    if not code.startswith('a1'):continue
    try:u=base64.urlsafe_b64decode(code[2:]+'===').decode()
    except:continue
   if u in seen or not u.startswith('https://'):continue
   seen.add(u);out.append([str(len(out)+1),k,title(z),u])
 return out
def browseweb(pattern='.',after=0,end=9999):
 for i,k,t,u in suggestions():
  if after<int(i)<=end and re.search(pattern,t+' '+unquote(u),re.I):print(i,k,hostname(u),t[:49])
def find(terms,path):
 save('work/'+path+'.tsv',[['WB','https://www.bing.com/search?'+U.urlencode({'q':q})]for q in terms.splitlines()if q.strip()])
if __name__=='__main__':browseweb()

