"""Read staged island and Japan archive cards. Emit only one record per venue and platform.
No network access or edits to the upstream selection."""
from sample import *
import csv
work=Path(__file__).resolve().parent
notes="""sg w212810 t576932 The Hill Street listing names exactly this gallery, shows firefighting history and matches the Tripadvisor ID shown on Wanderlog at 62 Hill Street. The separately listed Central Fire Station is a different subject.
sg w212829 t379351 The Wanderlog card at 140 Hill Street points to this Tripadvisor ID. The art gallery and historic building are the former police station. The shorter MCI and MCCY Building card t2341761 describes its coloured windows and adds no separate platform.
sg d6306939 t1888870 Both cards name Masjid Malabar in Kampong Gelam. The archived Tripadvisor excerpt specifically identifies the only Malabar mosque in Singapore.
sg w3896230 t446420 Sentosa Golf Club names its two championship courses on the venue card.
sg w212788 t317393 The linked mosque in Little India has a variant spelling. The separate Masjid Abdul Gafoor card t2341783 has fewer observations on this same platform.
sg w212804 t9580678 The Waterway Point and SAFRA references confirm the Punggol Waterway Park card.
sg w212795 t9604652 Named private Musical Box Museum next to Thian Hock Keng.
sg w212818 t6677798 The Woodlands waterfront and the long jetty towards Johor Bahru identify the actual park.
sg d6306918 t20088625 The named Garden Rhapsody light show at Supertree Grove. Boat and bus packages are excluded.
sg d6306216 t338358 Named historic mosque on the Kampong Gelam side of Kallang.
sg w803758 t4355523 The Bukit Batok card describes Little Guilin and links to the same Google place.
sg w212813 t4432790 The gallery card identifies the maritime exhibition in Straits View.
sg w393474 t7396418 Named Admiralty Park in Woodlands, across the road from the distinct Waterfront Park.
sg w75219 t7613367 Named Yueh Hai Ching Temple with the paired shrines and its distinctive roof.
sg w212934 t14052790 The named park and Dairy Farm Quarry are identified on the Bukit Panjang card.
sg w5357876 t33881732 The title and Bukit Timah location match the nature park.
sg d9146382 t2341793 The name is a spelling variant for the Tank Road temple in the Museum planning area.
tw w1461640 t14176627 The name and Zhongzheng District both identify the PIPE live music venue.
hk w6971387 t25454334 The Hong Kong venue in Central is named in both cards.
ty t3837381 j3398664436 Unique named New National Theatre in the Hatsudai area, indexed on Jalan with western Tokyo theatres.
ty w79976 j2449218472 The full name identifies Kappabashi Kitchen Town in the Asakusa area.
ty w11870680 j2704285919 The Japanese name and food sample activity align with the Asakusa cafe.
ty w126922 j1693453306 The Japanese name and Bunkyo ward identify the baseball museum.
ty w116956 j2467382372 The bank’s currency museum in Chuo is identified by its full institutional name.
ty w126872 j1227737027 Japanese title identifies the specific metropolitan garden in Kita.
ty w79471 j534554268 Named national museum in the Ueno area.
ty w8118052 j3243698644 The named development is in Minato. The rating covers the complex.
ty w432812 j711641324 The named Tokyo flagship store is in the Odaiba area.
ty w126956 t5545212 The Wanderlog listing identifies the same Tripadvisor ID at this named garden in Bunkyo.
ty w432812 t14781660 The store listing identifies the named Tokyo flagship in Koto.
ty w459124 t20813783 The Nintendo Tokyo store in Shibuya has a separate listing from the Parco complex.
ty d3316062 t27948844 Akiba store in Chiyoda. The Shinjuku Yodobashi has its own card.
ky w786 j3998831875 The Japanese title unambiguously names the Shugakuin Imperial Villa.
ky w1072905 j1953433711 The tea room title names the Kyoto Ichijo branch.
ky d14700450 j3717675342 The Japanese card specifically names the river delta.
ky w394941 j2746974572 The broader Kamo River is the subject, separate from the delta.
ky w1706070 j4261302659 The Japanese hall name and the concert category identify Kyoto Concert Hall.
ky w125660 j2067315199 Full Japanese name of the municipal Kyocera art museum.
ky w487752 j3463595274 The merchant street’s full Japanese name matches the Shinkyogoku arcade.
ky d5645679 t21265666 Demachi Masugata Shopping Street is explicitly named.
os w7991318 j2787284400 The ninja experience cafe and Dotonbori are named together.
os w126135 j3160641039 The Japanese cathedral name and Chuo ward both match.
os w474287 j283400498 The Japanese title identifies the Osaka Ukiyoe Museum in Chuo."""
def make():
 src={c:{v['key']:v for v in load(f'islands/{c}.ta.json' if c in ('sg','tw','hk') else f'japan/{c}.indexes.json')} for c in ('sg','tw','hk','ty','ky','os')}
 stash=collections.defaultdict(list);ex=[];log=[]
 for line in notes.splitlines():
  c,k,t,why=line.split(' ',3)
  o=src[c][t].copy()
  o.pop('location',None)
  assert 'linked'not in o and o.get('r')and o.get('v')
  o.update(joint=k,addr='',lat=None,lon=None,source='Jalan'if t[0]=='j'else 'Tripadvisor',platform=t[0])
  stash[c].append(o)
  r=vis[c].get(k)
  if r is None:
   r=next(s for s in before()[c]['rows'] if s['key']==k)
  log.append([c,k,t,r['name'],o['r'],o['v'],o['url'],why])
 for c,xs in stash.items():
  assert len({(o['joint'],o['platform']) for o in xs})==len(xs)
  for k in sorted({o['joint'] for o in xs}):
   a=next(v for v in before()[c]['rows'] if v['key']==k)
   proof={p['type']:(p['rating'],p['reviews']) for p in a['proof']}
   for o in xs:
    if o['joint']==k:
     assert o['platform']not in proof
     proof[o['platform']]=(o['r'],o['v'])
   q=sum(v*math.sqrt(n) for v,n in proof.values())/sum(math.sqrt(n) for v,n in proof.values())
   g=a['group'];b=policy['scales'][c];N=a['reviews']
   assert max(n for _,n in proof.values())==N
   m=sum(v>=policy['agreement'][g] and n>=100 for v,n in proof.values())
   bands=[name for name,(nmin,fac,vmin,qmin)in policy['bands'][g].items()if N>=max(nmin,fac*b)and a['rating']>=vmin and q+1e-12>=qmin and (name!='Agreement' or m>=2)]
   if not bands:ex.append((c,k,a['name'],q))
  print(c,len(xs))
  (work/f'{c}.add.json').write_text(json.dumps(xs,ensure_ascii=False,indent=1)+'\n')
 print('removed',ex)
 with open(work/'joins.tsv','w') as h:
  w=csv.writer(h,delimiter='\t',lineterminator='\n')
  w.writerow(['city','target','secondary','visit','rating','count','url','basis'])
  w.writerows(log)
if __name__=='__main__':make()
