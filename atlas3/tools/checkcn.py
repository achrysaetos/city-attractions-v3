from public import *
def loc(t):
 blob=clean(' '.join(t.xpath('//body//text()[not(ancestor::script) and not(ancestor::style)]')))
 intro=blob.split('用户点评 (')[0]
 print(intro[250:500],flush=True)
 return dict(title=''.join(t.xpath('//title/text()')),hits=re.findall(r'地址 (.{1,48})',intro))
if __name__=='__main__':
 u='https://you.ctrip.com/sight/osaka293/1568532.html'
 o=Client().get(u,'raw/verify/os-c18315111.json',loc)
 print(o.get('hits',[]))

