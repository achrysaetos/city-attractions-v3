from public import *
from selectlinks import *
def scan(label,pt,matcher,cap=2300):
 ids=collect('sh',pt)
 out=Path('desk/'+label+'.txt')
 exist={x.split()[0] for x in out.read_text().splitlines() if x.startswith('https://') and '503' not in x} if out.exists() else set()
 fails=0
 for u in groupurls([u for u in ids if u not in exist],2):
  content=read(u,matcher,cap)
  print(content.splitlines()[0][:120],flush=True)
  if '503' in content.splitlines()[0]:
   fails+=1
   if fails>=2:break
   continue
  fails=0
  with out.open('a') as f:f.write(content+'\n')
if __name__=='__main__':
 scan('sh-advice',r'travelchinaguide.com/(attraction/shanghai/(lujiazui|qibao-ancient-town|museum-people-square|jewish-refugees-museum|urban-planning-exhibtion-hall|art-museum|science-technology-museum|former-french-concession|sinan-road|suzhou-creek|wukang-road|financial-center|jinmao|century-park|botanical-garden|wild-animal-zoo|xin-tian-di|famous-temples)|cityguides/shanghai/(nightlife|shopping|shopping-malls|dining/(local|snack|teahouse|cafe|seafood|dessert|vegetarian|special)))\.htm$',r'walk|nearby|museum|address|tips|route|open|close|reser|hours|map|gallery|special|history|renovat|featur|serv|architect|road|important|pavilion|view|one of|famous|experience|tower|rock|building|shop|exhibition|signature|fashion|clothes|entrance|selection|sight|variety|entrance|dumpling|noodle|food|traditional|delicious',3000)
