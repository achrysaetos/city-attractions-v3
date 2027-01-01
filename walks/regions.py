"""Build a city-specific base graph without inferring road crossings or joining islands."""
from collections import Counter, defaultdict
from math import cos, radians, hypot, floor
from pathlib import Path
import gzip
import json

from extract import load
from streets import PUBLIC, PATHS, STREETS, restricted, distance, flags

ROOT = Path(__file__).resolve().parent.parent
# Extend past the outer approaches to the atlas. Extra seeds keep public
# paths without any place pins, including water edges and linear parks.
MARGIN = dict(ty=1360, ky=1950, os=1590, hk=1620, tw=1740, sg=1520, bj=2320,
              sz=2350, gz=2050, bk=1850, se=1590)
EXTRA = {
    'ty':[(139.728,35.682),(139.735,35.65),(139.793,35.672),(139.809,35.653),
          (139.707,35.713),(139.725,35.718),(139.662,35.663),(139.778,35.727)],
    'hk':[(114.139,22.274),(114.167,22.245),(114.125,22.204),(114.20,22.319),
          (114.223,22.417),(114.159,22.379),(114.086,22.322),(114.246,22.244),
          (114.212,22.289),(114.008,22.446),(114.172,22.448),(114.183,22.442),
          (114.213,22.317),(114.19,22.303),(114.196,22.312),(114.197,22.325),
          (114.125,22.279),(114.187,22.241),(114.16,22.236),(114.226,22.32),
          (114.15,22.50),(114.261,22.302),(114.266,22.296),(113.982,22.378)],
    'ky':[(135.761,35.035),(135.746,35.007),(135.772,35.053),(135.675,35.032)],
    'sg':[(103.819,1.278),(103.808,1.284),(103.787,1.309),(103.776,1.346),
          (103.840,1.347),(103.899,1.301),(103.928,1.306),(103.948,1.361),
          (103.88,1.296),(103.866,1.302),(103.958,1.404),(103.984,1.412),
          (103.797,1.281),(103.817,1.343),(103.77,1.366),(103.931,1.413),
          (103.893,1.407),(103.904,1.389),(103.854,1.393),(103.82,1.395),
          (103.951,1.380),(103.863,1.420),(103.869,1.409)],
    'bk':[(100.490,13.718),(100.503,13.773),(100.533,13.735),(100.550,13.748),
          (100.424,13.496)],  # Shared walk and cycleway to the Gulf of Thailand
    'se':[(126.967,37.575),(126.919,37.549),(127.031,37.572),(127.023,37.522),
          (126.998,37.546),(126.950,37.555)],
    'tw':[(121.507,25.045),(121.512,25.075),(121.529,25.021),(121.55,25.044),
          (121.542,24.990),(121.585,25.034)],
    'gz':[(113.269,23.109),(113.313,23.111),(113.293,23.125),(113.24,23.135)],
    'sz':[(113.999,22.515),(113.952,22.498),(113.933,22.467),(114.047,22.527)],
    'os':[(135.516,34.689),(135.492,34.668),(135.479,34.674)],
    'bj':[(116.388,39.903),(116.397,39.941),(116.443,39.92)],
}


def records(code):
    with gzip.open(ROOT/'data/atlas.bin','rt',encoding='utf8') as f:
        return json.load(f)['cities'][code]


# Outdoor paths marked as service roads. Explicit restrictions on a way
# or a node always win, even on a reviewed route.
SERVICE_STREETS = {
    # The small circulation loop at Lumphini Gate 1, between
    # the public path from the lake and the marked Green Mile ramp.
    # Only the forecourt. Do not use the parallel parking aisle.
    # The northeast entrance from Ratchadaphisek to the footpath
    # by the lake at Benjakitti. The park-side vehicle gate stays out.
    # West bank of Taksin Bridge. The one shared access lane
    # from the public steps to the Charoen Nakhon sidewalk.
    # Never use either road deck or the private driveways to the south.
    # Khlong Toei market. Follow only the three named market sois
    # (3, 5, 7) between the Rama IV sidewalk and Sunthon Kosa.
    'bk': {1225168191, 1306709470, 153126746, 25507615, 25507634, 25507698},
    # Yuexiu Park. Internal circulation on either side of the Five Rams
    # (the two stair approaches), and the lakeside road to Zhenhai Tower.
    # No assumed link across Jiefang Road or through the park entrance.
    'gz': {330743135, 330743119, 330746858, 1071280300,
           # Visitor circuit inside the South China National Botanical
           # Garden. The garden map shows both lake crossings, Pukui,
           # Mangguo and Dawangye roads. No outside connection.
           484475928, 484475930, 484475932, 484475937, 484558470, 484558488,
           484558490, 484558494, 484558511, 1355167314, 1355167315, 1355167321,
           # Inside Haizhu Wetland, links between the education centre,
           # the footbridges and the fruit trellis. Omit the private drive.
           531628676, 1186509361, 1186509362, 1186509363,
           1186509364, 1186509367, 1186509368,
           # Processional approach to Tianhou Square inside the palace.
           # Neither the off-limits Tianhou Road nor the parking lanes.
           1038748144},
    # Short shared stretch of Cheung Pak Road joining the two halves of
    # Cheung Chau Family Walk on the way to the North Lookout Pavilion.
    'hk': {960072477},
    # Meiji Jingu's Yoyogi entrance. The shrine map (TYmap) shows
    # the marked northern approach from the torii out to the street.
    # Follow the pavement beside the short shared entrance road.
    'ty': {39683374,
           # Visitor map of the Edo-Tokyo Open Air Architectural Museum.
           # West houses, the north path to the bathhouse and the street
           # of shops. The book limits this area to the traced circuit.
           340384011, 611990410, 340383987, 340383977, 341368746, 1510684341},
    # The public upper end of Zhongshan Road to Thermal Valley (G242).
    # Stop outside the admission gate. No spa entrance or path through it.
    'tw': {228321732},
    # Outdoor lanes of the former Tanglin Barracks, now shops and
    # galleries on Dempsey Road. Leave delivery and parking aisles out.
    'sg': {25584252, 170098955, 183321504, 241574417, 241574418, 241577557,
           270465588, 464811041, 464811043, 464811044, 527665601, 527665610,
           639886487, 639886488, 642059001, 643866426, 643871957, 650982337,
           681387406, 721703579, 721703580, 721703581, 721703582, 721703583, 830747831},
    # OCT Loft, between Wenchang Street and Wenchang South Street.
    # At Haibin the west access lane joins Jilong 4th Street to the
    # steps under Binhe Boulevard. Stop at the stairs on the north side
    # of the block (see street_graph). Keep the parking aisles out.
    'sz': {435827462, 815147468, 229037017},
    # The 798 Art District. Circulation streets named on site.
    'bj': {33656118, 1240084103, 1130860249, 57885666, 58867973},
    # Public sections of Ninenzaka, the path across Maruyama Park to
    # Yasaka, and the exterior Nanzen-ji approach to the aqueduct.
    'ky': {1491152444, 1569088149, 328731585, 81676938},
}


# Scheduled crossings carry the warning on the actual edges in both directions.
# The operator withdrew Haixin reservations on 28 January 2025 (G1173 in
# the Guangzhou book). Only the main wooden footway, never the closed stairs
# or the second deck. Recheck this decision when updating the map.
TIMED = {
    'gz': [({1024168459}, None, None,
            'Haixin Bridge posts 7 am to 11 pm, last entry 10:45 pm. Allow for security and crowd limits. Check before crossing. Guangzhou Bridge is farther west.')],
    'sg': [({47248784, 47248786, 47248787, 451777726, 528905435}, '07:00-19:00', None,
            'The rainforest boardwalk and steps at the Botanic Gardens are marked open 7 am to 7 pm. Check local notices. Use the Palm Valley paths outside these hours.')],
    'ty': [({852229507, 852229510, 1054588394}, 'Mo-Su 07:00-22:00', 'no @ (22:00-07:00)',
            'Sumida River Walk gates are marked open 7 am to 10 pm. Check locally. Outside those hours cross at Azuma Bridge instead.')]
}


def public(code,t,way=None):
    h=t.get('highway')
    if code == 'se' and (t.get('name') in ('탈출 사다리','세운상가 공중보행데크','공중보행로')):
        # Escape ladder at Supyo Bridge. Leave the Sewoon elevated
        # walks out until public access during redevelopment is clear.
        return False
    for ids, hours, condition, notice in TIMED.get(code, ()):
        if way in ids:
            t = dict(t)
            if code == 'gz' and (t.get('name') != '海心桥' or t.get('bridge') != 'yes' or
                                 t.get('surface') != 'wood' or t.pop('foot', None) != 'permit'):
                return False
            if code == 'sg' and (t.get('bridge') != 'boardwalk' or t.get('surface') != 'wood'):
                return False
            expected = 'steps' if code == 'sg' and way == 47248787 else 'footway'
            if (h != expected or t.pop('opening_hours', None) != hours or
                    t.pop('foot:conditional', None) != condition):
                return False
    # The roads open to walkers inside Singapore Botanic Gardens
    # explicitly permit pedestrians on otherwise restricted drives.
    # Limit the override to the named visitor paths and plaza connections.
    if (code == 'sg' and h == 'service' and t.get('foot') == 'yes'
            and t.get('access') == 'private' and way in (
                47248794, 47248797, 47248802, 47248803, 95760481, 95760483,
                464810986, 464810988, 464810989, 464810990, 464810991, 643877327,
                644643263, 644643274, 646477951, 646477953, 646477955, 646696199,
                647087511, 647104793, 647106242, 647131637, 660641789, 660641790, 727673088)):
        t = dict(t)
        t.pop('access')
    # The paths meet different points on these pedestrian plazas.
    # Follow the mapped edge without inventing a diagonal shortcut.
    # Osaka Castle, Lianhuashan summit and the forecourts of Shenzhen
    # Library and Concert Hall on either side of Fuzhong 1st Road.
    # At Longfusi the pedestrian street meets opposite sides of the
    # plaza between the bookshops and Dongsi (G373, LB14p73).
    forecourt = h == 'pedestrian' and (
        (code == 'sg' and way == 47266918 and t.get('name') == 'Orchid Plaza') or
        (code == 'os' and way == 401627894) or
        (code == 'bj' and way == 1386116550 and t.get('name') == '隆福寺街') or
        (code == 'sz' and way in (269925476, 269925473, 270041725, 270041720, 776182786, 776182804)))
    # Only the pedestrian bridge into Seonyudo Park. Do not allow
    # pedestrians on the parallel road decks of Yanghwa Bridge.
    if (code == 'se' and way == 270322121 and h == 'footway' and t.get('bridge') == 'yes'
            and t.get('name:en') == 'Seonyu Bridge'
            and t.get('access:conditional') == 'yes @ 6:00-24:00'):
        t = dict(t)
        del t['access:conditional']
    # Badaling. Steps on the restored wall to North Six. The closed
    # battlements at North Seven stay out. The signed visitor stairs
    # alongside them lead back onto the wall for the climb to Eight.
    if (code == 'bj' and way == 89351141 and h == 'steps' and
            t.get('foot') == 'yes' and t.get('barrier') == 'city_wall' and
            t.get('access') == 'permissive'):
        t = dict(t)
        del t['access']
    # Inside the ticketed part of Gubei Water Town. Only the visitor
    # footways by the dye house and the bridges to the temple and wharf.
    # The hotel roads and private lanes are outside this walk.
    if (code == 'bj' and h == 'footway' and t.get('access') == 'customers'
            and way in (1558827106, 1105212512, 589599429, 1444009471, 1444009458,
                        1444009468, 1444009469, 589599432)):
        t = dict(t)
        del t['access']
    # North landing of the Haibin subway. This 65 m path explicitly
    # designates walking. The intersecting restricted path 808268029
    # and the unconnected pedestrian bridge to the west stay out.
    if (code == 'sz' and way == 776897370 and h == 'cycleway'
            and t.get('access') == 'permissive' and t.get('foot') == 'designated'):
        t = dict(t)
        del t['access']
    if restricted(t) or (t.get('area')=='yes' and not forecourt) or t.get('motorroad')=='yes':
        return False
    if t.get('access:foot','yes') not in PUBLIC or t.get('oneway:foot','no') not in ('no','0','false'):
        return False
    if t.get('conveying','no')!='no' or t.get('ford','no')!='no' or t.get('informal')=='yes':
        return False
    if t.get('trail_visibility') in ('bad','horrible','no') or t.get('fee')=='yes':
        return False
    if t.get('sac_scale'):
        # The Prunus and Petai boardwalks have one inland return trail.
        # Keep only the lower section and the marked connections from
        # the reservoir. No routes over the one-way TreeTop Walk.
        if code == 'sg' and t.get('sac_scale') == 'hiking' and t.get('name') == 'MacRitchie Nature Trail':
            return ((way == 146881458 and h == 'path' and t.get('trail_visibility') == 'excellent')
                    or (h == 'footway' and way in (842398482, 44348660, 531352846, 531352847,
                                                  146881457, 149899203)))
        # Two self-contained Yangmingshan visitor walks (G81, G74).
        # The marked grassland circuit and the surfaced visitor paths
        # beside Xiaoyoukeng. Do not take the summit trails, highway,
        # parking aisles or maintenance paths between these walks.
        if (code != 'tw' or t.get('sac_scale') != 'hiking' or h not in ('footway','steps')
                or t.get('tunnel', 'no') != 'no'):
            return False
        # Jiantan trailhead at Zhongshan North Road and the short, paved
        # stair links from the city-view path to the ridge junction (G212,
        # G074). Keep the breaks at barriers. No unsigned hillside shortcuts.
        if (way in (587704297, 587704300, 587704309, 630196797, 1112706241, 1236284897)
                and t.get('trail_visibility') == 'excellent' and t.get('surface') == 'paving_stones'
                and t.get('name') in ('劍潭山親山步道', '圓山市景步道')):
            return True
        return ((t.get('trail_visibility') == 'excellent' and
                 t.get('name') in ('擎天崗環狀步道', '小油坑箭竹林步道'))
                or (way == 1227469122 and t.get('name') == '小油坑箭竹林步道')
                or way in (53472024, 368750445, 513612184, 703401215))
    walk=t.get('foot') in PUBLIC
    if code == 'se' and t.get('name', '').startswith('북촌로11') and way not in BUKCHON:
        return False
    if code == 'sg':
        # Lit, short pedestrian passage on Collyer Quay outside the
        # Fullerton Bay Hotel (L814, G469). Stay outside hotel corridors.
        if (way == 542186281 and h == 'pedestrian' and t.get('lit') == 'yes'
                and t.get('tunnel') == 'building_passage'):
            return True
        # Use the designated shared path through the Gateway Avenue
        # underpass. The gates on the covered boardwalk remain closed.
        if (way == 1013521886 and h == 'cycleway' and t.get('tunnel') == 'yes'
                and t.get('foot') == 'designated'):
            return True
        # Pulau Ubin village to Chek Jawa (G611, G225, L4563). Stop
        # before the closed trail and stay off mountain bike tracks.
        if (way == 531799900 and h == 'footway' and walk and t.get('tunnel') == 'building_passage'):
            return True
        if (way in (54725334, 262850497) and h == 'track'
                and t.get('surface') in ('gravel', 'compacted')):
            return True
        if way == 477119426 and h == 'residential' and t.get('name') == 'Jalan Batu Ubin':
            return True
    # Six short pedestrian passages under the roofs of Kyoto Gyoen’s
    # outer gates. The other four reviewed entrances use open paths.
    # Leave the parking aisles at Nakadachiuri out, as well as all
    # entryways to the imperial compounds. See GyoenMap and GyoenAccess.
    if (code == 'ky' and h == 'footway' and t.get('tunnel') == 'building_passage'
            and way in (554933736,551384657,551384698,551384706,554933733,554933745)):
        return True
    # Public paths at Osaka Castle through the Ote, Sakura and Aoya
    # gate structures. Do not open building passages in general.
    if (code=='os' and h=='footway' and t.get('tunnel')=='building_passage'
            and way in (512849358,375925856,1079011939,512849355)):
        return True
    # Nakanoshima's brick walking path continues below Naniwabashi.
    # The short footway under the deck is tagged as a culvert. Both
    # ends are on the park promenade, away from the carriageway above.
    if code=='os' and way==437051033 and h=='footway' and t.get('tunnel')=='culvert':
        return True
    if t.get('tunnel','no')!='no':
        # Public pedestrian subways matter in these cities. No roadway tunnels,
        # fare gates, underground concourses or passages with conditional hours.
        if (code not in ('hk','sg','ty','os','se','tw','bj','sz','gz') or
                h not in ('footway','steps','pedestrian') or t.get('tunnel')!='yes'):
            return False
    if h in PATHS:
        return True
    # In the Beijing survey the hutongs are mapped as alleys. Short pieces
    # of residential road also connect both ends of Yinding Bridge. Apply
    # the access and barrier checks above before accepting these classes.
    if h=='service' and t.get('service')=='alley' and code not in ('sg','hk'):
        return True
    if h=='service' and not t.get('service') and way in SERVICE_STREETS.get(code,()):
        return code != 'sg' or t.get('name') == 'Dempsey Road'
    # The marked park tracks connect the western end of the Sagano
    # bamboo path with the overlook, steps and riverside at Kameyama.
    if code=='ky' and h=='track' and way in (152194152,152194153,152194157,152194159,152194161,152194165):
        return True
    # Dadaocheng Water Gate 5. The crossing ends at the pedestrian gate
    # (3621422359). G215 and G500 identify the way from Minsheng to the
    # wharf. Admit the short threshold and link to the designated shared
    # path only, never the road running along the outside of the wall.
    if code == 'tw' and ((h == 'service' and way == 60787480 and t.get('name') == '堤外道路')
                         or (h == 'cycleway' and way == 382623052 and t.get('surface') == 'asphalt')):
        return True
    # In Seoul a named -gil is often a public side street tagged as
    # service rather than residential. Require a Korean street name,
    # exclude driveways, parking, tunnels and all access restrictions.
    if (code == 'se' and h == 'service' and not t.get('service') and t.get('name', '').endswith('길')
            and t.get('sidewalk') not in ('no','none','separate')
            and t.get('access', 'yes') == 'yes' and t.get('bridge','no') == 'no'):
        return True
    if h in ('cycleway','service','track'):
        return walk and t.get('service') not in ('driveway','parking_aisle','drive-through')
    # Ping Shan Heritage Trail (AMO). The lanes from the Tsui Sing Road
    # turn to Sheung Cheung Wai, Yeung Hau Temple and the study halls
    # have no separate pavements. Do not include the parking aisles at
    # the ancestral hall or open the village gates.
    if (code == 'hk' and h in ('residential','unclassified')
            and way in (107960558, 522533530, 327738398, 163214165, 114397215)):
        return True
    # Cheung Chau's low-speed shared lanes. Limit this to the named
    # waterfront, the two links across town and the beach path. Keep
    # every residential and mainland road under the standard rules.
    if (code == 'hk' and h == 'unclassified' and t.get('sidewalk') == 'no'
            and way in (30441321, 64195449, 150154811, 1343237848)):
        return True
    # At Huangpu two footpaths from the village meet the north end
    # of Punan Straight Street along this short local lane. Stop at
    # Xinwu Fifth Lane. The unclassified bridge to the north and the
    # road through the school district stay out.
    if (code == 'gz' and way == 1086458298 and h == 'unclassified'
            and t.get('bridge', 'no') == 'no'):
        return True
    # The two surface approaches to Haiyin Bridge have right-hand
    # pavements joined by the marked crossing (1021837601). Keep the
    # parallel foot=no ramps and the turn under the bridge out.
    if (code == 'gz' and h == 'secondary_link' and t.get('name') == '东晓路'
            and t.get('sidewalk') == 'right'
            and way in (576727979, 576727974, 576727984, 186109657)):
        return True
    if h not in STREETS:
        return False
    sidewalk = any(t.get(k) in ('yes','both','left','right') for k in ('sidewalk','sidewalk:left','sidewalk:right'))
    if t.get('sidewalk') in ('no','none','separate') and not walk:
        return False
    if t.get('bridge','no')!='no' and h in ('primary','secondary','tertiary') and not (walk or sidewalk):
        return False
    if h=='primary' and not (walk or sidewalk):
        if code in ('hk','sg') or not t.get('name'):
            return False
    if not t.get('name') and not walk:
        if h=='living_street':
            return True
        if h not in ('residential','unclassified','tertiary'):
            return False
        if code in ('bj','gz','sz') and h=='residential':
            return True
        if code in ('gz','sz','bj','hk','sg') and not sidewalk:
            return False
    return True


def neighborhood(code,city):
    y,x=city['center'][:2]
    cx=111195*cos(radians(y))
    size=210
    def cell(lon,lat):
        return floor((lon-x)*cx/size),floor((lat-y)*111195/size)
    keep=set()
    for lon,lat in [(p['x'],p['y']) for p in city['rows']]+EXTRA.get(code,[]):
        a,b=cell(lon,lat)
        d=MARGIN[code]/size
        radius=int(d)+1
        for i in range(-radius,radius+1):
            for j in range(-radius,radius+1):
                if hypot(i,j)<=d+.9:
                    keep.add((a+i,b+j))
    return lambda p: cell(*p) in keep


def name(t):
    if t.get('name') == '中華路二段307巷':
        return 'Lane 307, Section 2, Zhonghua Road'
    return (t.get('name:en') or t.get('name:ja-Latn') or t.get('name:ko-Latn')
            or t.get('name:th-Latn') or t.get('int_name') or t.get('name') or '')


def reduce_line(nodes,pts,retain,factor):
    # Discard only unbranched shape points within 1.5 m of the chord.
    # Keep short edges for matching entrances. Distances follow the original
    # geometry, even where an intermediate point is omitted from the display.
    left=0
    indices=[0]
    def simplify(a,b):
        if b<=a+1:
            indices.append(b)
            return
        x,y=pts[nodes[a]]
        dx,dy=pts[nodes[b]]
        dx,dy=(dx-x)*factor,(dy-y)*111195
        span2=dx*dx+dy*dy
        worst,split=2.25,None
        for k in range(a+1,b):
            xx,yy=pts[nodes[k]]
            xx,yy=(xx-x)*factor,(yy-y)*111195
            w=min(1,max(0,(xx*dx+yy*dy)/span2)) if span2 else 0
            err=(xx-w*dx)**2+(yy-w*dy)**2
            if err>worst:
                split,worst=k,err
        if not split and span2>65**2:
            split=(a+b)//2
        if split:
            simplify(a,split)
            simplify(split,b)
        else:
            indices.append(b)
    for k in range(1,len(nodes)):
        if k==len(nodes)-1 or nodes[k] in retain or k-left>=100:
            simplify(left,k)
            left=k
    return indices


# Short components can be destinations. Keep the paths at the Ming
# Sacred Way, Ditan Park and Xiannongtan inside their respective gates.
# At Toji the pond garden and the outer precincts remain separate.
ISOLATED = {
    # Two park interiors, the Fangcun tea storefronts, and the
    # visitor paths inside the two separate maritime temples.
    'gz': {4775032659, 5160403985, 12463493071, 9565986948, 10706093633},
    'bj': {273369191, 1875584710, 13622991374},
    'sg': {2687871193}, 'se': {5938859849},
    'ky': {1982877149, 1982863573},
}

# A named, explicitly selected market walk with posted hours. Do not
# insert it into the unrestricted street graph. The negative OSM IDs are
# local copies of real nodes on the very same way, isolated even at the
# street entrances. It has a separate admission note and outdoor alternatives.
LIMITED = {'ky': {66703315: '09:00-18:00'}}

# Seoul's published red zone (S1807). Offer a short daytime visit only,
# with a separate start at Bukchon-ro and a finish on Samcheong-ro. The
# independent network is never a public shortcut between those roads.
# Each interval uses the two real endpoints in the source way's order.
BUKCHON = {
    244509137: (892625703, 892625702),
    611143897: (892625702, 892625706),
    421738519: (892625706, 2518242562),
    419812041: (2518242562, 14428347781),
    421733175: (2518246233, 14428347781),
    788674824: (2518246233, 2518246234),
}


# Visitor paths within the Seolleung grounds. Keep the admission gate
# separate from the outside approach. The sacred processional ways do
# not form part of this walk (see S2923 in the Seoul book).
SEOLLEUNG = {
    239953119: (2477254546, 2477254467),
    239953132: (2477254529, 2477254467),
    239953130: (2477254529, 2477254523),
    239953127: (2477254523, 2477254546),
}


def street_graph(code,cache):
    city=records(code)
    meta,pts,ways=load(code,cache)
    inside=neighborhood(code,city)
    drop=set(meta.get('blockedWays',[]))
    counts=Counter()
    streets=[]
    separate = set(ISOLATED.get(code, ()))
    for way,refs,tags in ways:
        if code == 'se' and way in (773004584, 156922849):
            # Near Gwangjang the upper crosswalks and the lower paths at
            # Baeogae Bridge share map nodes. There is no mapped stair
            # between levels here. Keep the path geometry on both banks.
            lower = ({10296354652, 10296354657} if way == 773004584
                     else {10296354650, 10296354656})
            assert tags.get('layer') == '-1' and lower.issubset(refs)
            pts.update({-n:pts[n] for n in lower})
            refs = [-n if n in lower else n for n in refs]
        if code == 'se' and way in SEOLLEUNG:
            assert tags == {'access':'permissive', 'fee':'yes', 'highway':'footway'}
            assert way not in drop
            a,b = SEOLLEUNG[way]
            section = refs[refs.index(a):refs.index(b)+1]
            assert len(section) >= 2
            pts.update({-n:pts[n] for n in section})
            visit = [-n for n in section]
            separate.add(visit[0])
            counts.update(visit)
            if way == 239953127:
                assert 2477254540 in section
                counts[-2477254540] += 1
            streets.append((way,visit,tags))
            continue
        if code == 'se' and way in BUKCHON:
            assert public(code, tags, way) and way not in drop
            a,b = BUKCHON[way]
            section = refs[refs.index(a):refs.index(b)+1]
            assert len(section) >= 2
            pts.update({-n:pts[n] for n in section})
            visit = [-n for n in section]
            separate.add(visit[0])
            counts.update(visit)
            streets.append((way,visit,tags))
            # The stone steps can still be used from the west, where
            # they also serve streets outside the restricted lanes.
            if tags['highway'] != 'steps':
                continue
        if way in LIMITED.get(code,{}):
            rest = dict(tags)
            assert rest.pop('opening_hours') == LIMITED[code][way]
            assert public(code,rest,way) and way not in drop
            pts.update({-n:pts[n] for n in refs})
            refs = [-n for n in refs]
            separate.add(refs[0])
            counts.update(refs)
            streets.append((way,refs,tags))
            continue
        if way in drop or not public(code,tags,way):
            continue
        if code == 'gz' and way in (484475932, 484558470, 484558488):
            # Trim the garden roads at the visitor circuit junctions.
            a,b = {484475932: (4772268476,4772268443),
                   484558470: (4772268479,4773074443),
                   484558488: (4773074443,4773076048)}[way]
            refs = refs[refs.index(a):refs.index(b)+1]
            assert len(refs) >= 2
        if code == 'sz' and way == 229037017:
            # Use only the part from the western bend to the stair foot.
            assert refs[0] == 7614162645 and 7682467622 in refs
            refs = refs[:refs.index(7682467622)+1]
        if code == 'sg' and way == 146881458:
            # From the lakeside trailhead to the top of the Petai stairs.
            assert refs[0] == 563630553 and 661041698 in refs
            refs = refs[:refs.index(661041698)+1]
        seq=[]
        for v in refs:
            if inside(pts[v]):
                seq.append(v)
            else:
                if len(seq)>=2:
                    streets.append((way,seq,tags))
                    counts.update(seq)
                seq=[]
        if len(seq)>=2:
            streets.append((way,seq,tags))
            counts.update(seq)
    del ways
    retain={n for n,c in counts.items() if c>1}
    del counts
    bynode=defaultdict(list)
    factor=111195*cos(radians(city['center'][0]))
    arcs=[]
    for way,refs,t in streets:
        which=reduce_line(refs,pts,retain,factor)
        dist=[distance(pts[a],pts[b]) for a,b in zip(refs,refs[1:])]
        for i,j in zip(which,which[1:]):
            u,v=refs[i],refs[j]
            if u==v:
                continue
            d=max(1,round(sum(dist[i:j])*10))
            arcs.append((u,v,d,way))
            bynode[u].append(v)
            bynode[v].append(u)
    parts=[]
    while bynode:
        queue=[next(iter(bynode))]
        part=[]
        while queue:
            n=queue.pop()
            if n in bynode:
                part.append(n)
                queue.extend(bynode.pop(n))
        if len(part)>=65 or not separate.isdisjoint(part):
            parts.append(part)
    parts.sort(key=len,reverse=True)
    zone={n:i for i,part in enumerate(parts) for n in part}
    data={wid:t for wid,_,t in streets}
    arcs=[a for a in arcs if a[0] in zone]
    ways={a[3]:data[a[3]] for a in arcs}
    return meta, {n:pts[n] for n in zone},ways,arcs,zone


def pack(code,base,pts,ways,arcs):
    names=[]
    ids={}
    nodes=[]
    index={}
    for n in sorted(pts):
        x,y=pts[n]
        index[n]=len(nodes)//2
        nodes.extend((round((x-base[0])*1e5),round((y-base[1])*1e5)))
    edges=[]
    for u,v,d,w in arcs:
        t=ways[w]
        road=name(t)
        if road not in ids:
            ids[road]=len(names)
            names.append(road)
        edges.extend((index[u],index[v],d,(ids[road]<<5)|flags(t)))
    return dict(version=1,city=code,base=base,nodes=nodes,edges=edges,names=names),index
