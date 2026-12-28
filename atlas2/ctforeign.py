from rank import *
INTERNATIONAL={'os':'osaka293','ky':'kyoto430','ty':'tokyo294','hk':'hongkong38','sg':'singapore53','tw':'taiwan100076','tpe':'taipei360','kao':'kaohsiung756','nan':'tainan757','tai':'taichung1369'}
def init(c,f):
 CT.update(INTERNATIONAL)
 t=f.page('raw/ct/'+c+'/s001.json',CTPATH+'sight/'+CT[c]+'.html',ct_list)
 if not t:return
 print(c,CT[c],t['district'],t['source'],[(r.get('poiName'),r.get('commentScore'),r.get('commentCount'),r.get('districtId')) for r in t['rows'][:3]],flush=True)
if __name__=='__main__':
 f=Fetch(3.5)
 for c in sys.argv[1:]:init(c,f)
