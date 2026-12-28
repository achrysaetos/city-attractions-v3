
def hub(n,t,count,*,start=1,where=False,skip=(),labels=None,detail=None,**kw):
 h=sel(n,HHroot+'//h2|'+HHroot+'//h3',f'{start}-{start+count-1}')
 loc=[re.split(r' [—–] ',x,1)[1]if re.search(r' [—–] ',x)else ''for x in h]
 names=[re.split(r' [—–] ',x,1)[0]for x in h]
 if where:
  loc=[x.replace(' | ',' / ')for x in re.findall(r'(?:Address|Location|Where|Locations)\s*:\s*(.{0,225}?)(?=\s+(?:Contact|🚶|How|Getting|Opening|☎|Next|What)|$)',' '.join(cc(n,HHroot+'//p')))]
  assert len(loc)==len(h),(n,len(loc),loc)
 places=[((labels or {}).get(i,k),(detail or {}).get(i,v))for i,(k,v) in enumerate(zip(names,loc),1)if i not in skip]
 G(n,t,places,title=h1(n),**kw)
hub(262,'AAR AAAAAA',9,where=True,note='Hours vary widely, including daytime-focused markets. Verify evening openings for individual streets.')
hub(283,'S S S S E E S S A A S A E S S S S',17,where=True,detail={9:'Mong Kok to Tsim Sha Tsui, Kowloon'},alt={15:'Ting Kau Bridge',16:'Tsz Shan Monastery'},take='Seventeen named entries despite a sixteen-place headline',note='Includes landscape and heritage views, some reached by trail. Verify access to historic buildings and trail conditions.')
hub(292,'S S S A A E E E A E S S A S A S',18,where=True,skip=(1,10),take='Sixteen outdoor sunset suggestions',note='Airport maintenance area and dated observation deck information excluded. Use caution on hiking routes after dark.')
hub(300,'S',15,alt={15:'Clear Water Bay Country Park'},take='Country parks, with approach districts as given',note='Trailheads and permitted activities vary by park.')
hub(308,'E',11,detail={6:'Kowloon Peak, hazardous route'},note='Includes advanced trails. The guide warns of serious risks at Suicide Cliff. Check current trail restrictions and weather.')
hub(314,'E',13,alt={11:'Lamma Island Family Trail'},note='A 2023 hiking guide. Difficulty is route-dependent. Confirm trail access and forecast.')
hub(320,'S',22,take='Beach destinations and localities',note='A beach lead is not confirmation of safe swimming, facilities or lifeguards.')
hub(326,'S',12,labels={7:'Tsim Sha Shui Star Ferry Pier'},detail={3:'Tai Nan Street, Sham Shui Po',7:'King of Kowloon inscriptions'},alt={3:'Man Fung Building',7:'Tsim Sha Tsui Star Ferry Pier, King of Kowloon calligraphy'},take='Named street art stops, using the ferry pier location for the calligraphy entry',note='Street art may be repainted. View residential exteriors from public areas.')
omit('330','Residential relocation guide. Day trip material better served by G323.')
hub(338,'E',15,where=True,note='Day-use treatment leads only. A few entries give branch districts rather than street addresses. Check current service availability.')
def indoorhub():
 a=[x.split('Where:')[-1].strip()for x in cc(341,HHroot+'//p')if 'Where:'in x]
 spots=[];types=''
 for i in (1,3,7,8,9,10,11,13,14,15,16,17,22):
  for name in a[i-1].split(' – '):
   if i==15:
    spots.append(('Humid with a Chance of Fishballs Tours','Mahjong class'))
   else:
    m=re.fullmatch(r'(.+?) \(([^)]+)\)',name)
    spots.append(m.groups()if m else (name,''))
   types+='S'if i==13 else 'E'
 G(341,types,spots,title=h1(341),take='Specific providers of indoor sports, games, museums, craft workshops and family visits',note='2024 selection. Check the location of classes, age restrictions and current premises.')
indoorhub()
hub(343,'E',9,where=True,skip=(2,6,9),take='Selected established movie houses with street addresses',note='The April 2024 list requires checking before use. Omitted three uncertain or dated entries including the KITEC complex.')
omit('345','Collaboration disclosed.')
omit('347','Many brand recommendations are for online shopping only.')
hub(349,'S',15,where=True,detail={13:'Tsuen Wan, use the heading and directions. Conflicting street address.'},note='The Western Monastery directions and listed address disagree. Pak Tai Temple appears twice for two distinct sites.')
hub(351,'F',19,start=3,where=True,note='A 2024 dim sum selection. Verify branches before visiting, especially for addresses shared across a chain.')

