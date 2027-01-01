"""Read the pedestrian candidates for a region, retaining evidence needed to review access."""
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import time

# Bounds are west, south, east, north. Additional boxes are for detached visits.
REGIONS = {
    'ty': ('ka', [(139.535,35.548,139.91,35.779),(139.38,35.68,139.46,35.745),(139.211,35.59,139.288,35.65),
                  (139.502,35.708,139.526,35.724),(139.417,35.615,139.442,35.636),(139.390,35.639,139.415,35.660)]),
    'os': ('kn', [(135.395,34.595,135.60,34.755)]),
    'ky': ('kn', [(135.635,34.902,135.85,35.135)]),
    'sz': ('sz', [(113.815,22.451,114.262,22.622),(114.249,22.564,114.351,22.644),
                  (114.47,22.455,114.60,22.626),(113.722,22.683,114.005,22.799),
                  (114.218,22.678,114.317,22.775),(113.993,22.609,114.147,22.774)]),
    'gz': ('sz', [(113.175,23.027,113.511,23.238),(113.25,22.853,113.45,23.028),(113.559,22.716,113.663,22.831)]),
    'bj': ('bj', [(116.146,39.786,116.565,40.069),(116.595,39.823,116.735,39.929),
                  (116.000,40.344,116.018,40.363),(116.5,40.38,116.62,40.46),(116.175,40.21,116.277,40.319),
                  # Gubei Water Town, Jietai Temple, Zhoukoudian and Stone Scripture Mountain
                  (117.257,40.642,117.275,40.654),(116.077,39.866,116.083,39.872),
                  (115.922,39.686,115.928,39.691),(115.774,39.612,115.782,39.623)]),
    'tw': ('tw', [(121.42,24.935,121.66,25.198)]),
    'hk': ('sz', [(113.826,22.15,114.438,22.555)]),
    'sg': ('ms', [(103.655,1.209,104.021,1.478)]),
    'bk': ('bk', [(100.39,13.60,100.737,13.922),(100.39,13.483,100.514,13.597)]),
    'se': ('se', [(126.802,37.435,127.166,37.687)]),
}

MAPS = {'ka':'japan/kanto', 'kn':'japan/kansai', 'sz':'china/guangdong', 'bj':'china/beijing',
        'tw':'taiwan', 'ms':'malaysia-singapore-brunei', 'se':'south-korea', 'bk':'thailand'}
TAGS = ('highway name name:en name:ja name:ko name:zh name:zh-Hant name:ja-Latn name:ja_rm name:ko-Latn '
        'name:zh-Latn name:th name:th-Latn alt_name loc_name short_name:en int_name official_name ref '
        'foot access access:foot pedestrian sidewalk sidewalk:left sidewalk:right foot:conditional access:conditional '
        'opening_hours indoor covered construction locked barrier entrance tunnel area motorroad oneway:foot '
        'conveying bridge footway crossing level layer surface trail_visibility sac_scale smoothness '
        'service vehicle footway:surface informal lit steps step_count ford seasonal fee toll access:lanes').split()
WAYS = {'residential','living_street','unclassified','pedestrian','footway','steps','path','secondary','tertiary',
        'primary','service','cycleway','primary_link','secondary_link','tertiary_link','track','road','bridleway'}
# Kyoto Gyoen's public garden surrounds several distinct, controlled
# compounds. The ministry's walking map and access policy (GyoenMap,
# GyoenAccess) cover these outer entrances. Retain the fences, palace,
# state guest house and separate entry gates inside the perimeter.
GYOEN = {
    1150298393: '乾御門', 5325050265: '蛤御門',
    5325050538: '石薬師御門', 5325050553: '今出川御門', 5354975973: '寺町御門',
    5556969796: '堺町御門', 1150298094: '今出川口', 1150299050: '出水口',
    3289558865: '富小路口', 5355025313: '椹木口',
}


def extract(path, keys, output):
    import osmium
    from streets import blocked, restricted
    start=time.time()
    path=Path(path)
    bounds={code:REGIONS[code][1] for code in keys}
    points={code:{} for code in keys}
    ways={code:[] for code in keys}
    ban=set()
    reader=osmium.FileProcessor(str(path)).with_locations('sparse_mem_array').with_filter(
        osmium.filter.KeyFilter('highway','barrier','foot','foot:conditional','access:conditional',
                                'indoor','construction','locked','access','opening_hours','entrance','ford'))
    timestamp=reader.header.get('osmosis_replication_timestamp')
    with path.open('rb') as f:
        h = hashlib.sha256()
        for chunk in iter(lambda:f.read(2**20),b''):
            h.update(chunk)
    print(keys,timestamp,h.hexdigest(),flush=True)
    for obj in reader:
        if obj.is_node():
            # Osaka Castle’s Ote gate, Taipei’s three flood gates and
            # Tanglin Gate at Singapore Botanic Gardens, Lumphini Gates
            # 1–6, the cross-park walk in Benjakitti and the south gate
            # of Sun Yat-sen Memorial Hall in Guangzhou. Each admits
            # pedestrians. The west gate of Memorial Hall stays excluded.
            on_foot = (obj.id in (2484917116, 3621422359, 3621422358, 3858388780, 602215681,
                                  11072390866, 297717553, 311075011, 358871215, 358871216,
                                  2080471503, 2078099606, 6176381011, 11633681195)
                       and obj.tags.get('barrier') == 'gate'
                       and obj.tags.get('foot') == 'yes' and not restricted(obj.tags)
                       and obj.tags.get('locked', 'no') == 'no' and not obj.tags.get('highway'))
            # Both gates of Tokyo's Sumida River Walk have identical posted
            # hours to the three footways. Use only this exact schedule,
            # and carry it through to every plan and export using the span.
            timed = (obj.id in (7949448596, 9663212548) and
                     obj.tags.get('barrier') == 'gate' and
                     obj.tags.get('opening_hours') == '07:00-22:00' and
                     not restricted({e.k: e.v for e in obj.tags if e.k != 'opening_hours'}) and
                     obj.tags.get('locked', 'no') == 'no' and not obj.tags.get('highway'))
            # West gate and the vehicle barrier at Quarry Bay Park. Both
            # are marked public, on the pedestrian path from Hoi Yu Street
            # to the fireboat. Keep private driveways and other gates out.
            quarry = (obj.id in (3005306816, 3005306824)
                      and obj.tags.get('access') == 'yes' and not restricted(obj.tags)
                      and obj.tags.get('locked', 'no') == 'no' and not obj.tags.get('highway')
                      and ((obj.id == 3005306824 and obj.tags.get('barrier') == 'gate')
                           or (obj.id == 3005306816 and obj.tags.get('entrance') == 'yes'
                               and obj.tags.get('motor_vehicle') == 'no' and obj.tags.get('barrier') == 'yes')))
            # Qingtiangang's marked walking trail crosses cattle fences at
            # narrow pedestrian squeezes. Never route through a fence,
            # livestock gate, or an access restriction.
            stile = (obj.id in (2319980977, 2319981034, 2319981046, 2319990464, 9311646264,
                                9311646265, 11395219582, 11395342815, 11397082173)
                     and obj.tags.get('barrier') == 'stile' and obj.tags.get('stile') == 'squeezer'
                     and not restricted(obj.tags) and not obj.tags.get('highway'))
            # Vehicle block on paved, pedestrian Bonham Street where it
            # meets Boat Quay. Both sides are on the same pedestrian way.
            # No permission to cross the adjacent South Canal Road gate.
            bonham = (obj.id == 11135395385 and obj.tags.get('barrier') == 'block'
                      and len(obj.tags) == 1)
            # HortPark west exit, on the foot=yes link to the signed
            # Kent Ridge walk. The gate's hours match NParks. The locked
            # service gate immediately north of it stays blocked.
            hort = (obj.id == 12383814086 and obj.tags.get('barrier') == 'swing_gate'
                    and obj.tags.get('access:conditional') == 'yes @ 06:00-23:00'
                    and len(obj.tags) == 2)
            # Benjakitti Forest Park. The public Skywalk Entrance and
            # Gate 3 connect to the Green Mile. Motor traffic is excluded.
            benja = (obj.id in (9362757900, 280168688)
                     and obj.tags.get('barrier') == ('gate' if obj.id == 9362757900 else 'lift_gate')
                     and obj.tags.get('access') == 'yes' and obj.tags.get('entrance') == 'yes'
                     and obj.tags.get('vehicle') == 'no' and not restricted(obj.tags)
                     and obj.tags.get('locked', 'no') == 'no' and not obj.tags.get('highway'))
            # Walk-in entrance at the northeast corner of Benjakitti
            # Lake, from the Ratchadaphisek pavement to the park path.
            lake = (obj.id == 11732894582 and obj.tags.get('barrier') == 'gate'
                    and obj.tags.get('access') == 'permissive' and len(obj.tags) == 2)
            garden = (obj.id in GYOEN and obj.tags.get('name') == GYOEN[obj.id]
                      and obj.tags.get('barrier') in ('gate','entrance')
                      and not restricted(obj.tags) and not obj.tags.get('highway')
                      and obj.tags.get('locked', 'no') == 'no')
            if ((blocked(obj.tags) and not (on_foot or timed or quarry or stile or bonham or hort or benja or lake or garden))
                    or obj.tags.get('entrance') in ('private','emergency','exit') or
                    obj.tags.get('ford') not in (None,'no')):
                ban.add(obj.id)
            continue
        if not obj.is_way() or obj.tags.get('highway') not in WAYS or len(obj.nodes)<2:
            continue
        p=obj.nodes[0].location
        if not p.valid():
            continue
        x,y=p.lon,p.lat
        for key,boxes in bounds.items():
            if not any(l-.02<x<r+.02 and b-.02<y<t+.02 for l,b,r,t in boxes):
                continue
            tags={e.k:e.v for e in obj.tags if e.k in TAGS}
            sequence=[]
            for v in obj.nodes:
                if not v.location.valid() or v.ref in ban:
                    if len(sequence)>1:
                        ways[key].append((obj.id,sequence,tags))
                    sequence=[]
                    continue
                x1,y1=v.lon,v.lat
                if not any(l<=x1<=r and b<=y1<=t for l,b,r,t in boxes):
                    if len(sequence)>1:
                        ways[key].append((obj.id,sequence,tags))
                    sequence=[]
                    continue
                points[key][v.ref]=(x1,y1)
                if not sequence or v.ref!=sequence[-1]:
                    sequence.append(v.ref)
            if len(sequence)>1:
                ways[key].append((obj.id,sequence,tags))
    for code in keys:
        print(code,len(points[code]),len(ways[code]),round(time.time()-start),flush=True)
        dest=Path(output)/f'{code}.json.gz'
        meta=dict(timestamp=timestamp,sha256=h.hexdigest(),region=MAPS[REGIONS[code][0]],boxes=bounds[code])
        with gzip.open(dest,'wt',encoding='utf8',compresslevel=2) as f:
            json.dump([meta,points.pop(code),ways.pop(code)],f,separators=(',',':'),ensure_ascii=False)
        print(dest,dest.stat().st_size,flush=True)

def load(code,folder):
    with gzip.open(Path(folder)/f'{code}.json.gz','rt',encoding='utf8') as f:
        meta,points,ways=json.load(f)
    return meta,{int(n):tuple(pt) for n,pt in points.items()},ways

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pbf', type=Path)
    parser.add_argument('codes',nargs='+',choices=REGIONS)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if len({REGIONS[c][0] for c in args.codes})!=1:
        parser.error('Extract cities from the same region together.')
    args.output.mkdir(parents=True,exist_ok=True)
    extract(args.pbf,args.codes,args.output)
