from public import *
def phrases(u,pt='',width=48,maxlines=8):
 try:r,x,d=get(u)
 except Exception as e:print(u,repr(e));return True
 if x is None:print(u,r.status_code);return r.status_code not in (429,503)
 body=norm(' '.join(t for t in x.xpath('//body//text()[not(ancestor::script or ancestor::style)]') if t.strip()))
 print(r.url,today(),(' '.join(x.xpath('//title/text()'))).strip(),len(body),flush=True)
 if pt:
  end=-1
  for mt in re.finditer(pt,body,flags=re.I):
   if mt.start()<end:continue
   print(body[max(end,mt.start()-width,0):(end:=mt.end()+width+40)].strip(),flush=True)
   maxlines-=1
   if maxlines<=0:break
 else:print(body[:420],flush=True)
 return True
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('urls',nargs='+');p.add_argument('-p',default='');p.add_argument('-w',type=int,default=48);p.add_argument('-n',type=int,default=8)
 a=p.parse_args()
 for u in groupurls(a.urls,1.6):
  if not phrases(u,a.p,a.w,a.n):break
