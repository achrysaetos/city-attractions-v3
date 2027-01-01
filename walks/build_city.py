"""Compile a reviewed walk book against its dated OSM graph.

Each ordered node pair is an actual edge. A new extract must be reviewed
rather than silently finding another route between old endpoints.
"""
import argparse
from collections import defaultdict
import gzip
import hashlib
import heapq
import json
from pathlib import Path
import re

from regions import ROOT, TIMED, pack, records, street_graph
from streets import distance

BOOKS = ROOT / 'walks/books'
CREDIT = '© OpenStreetMap contributors · https://www.openstreetmap.org/copyright'
LICENSE = 'Open Database License 1.0 · https://opendatacommons.org/licenses/odbl/1-0/'


def streets(book, source):
    """Apply local decisions, then discard components with no usable itinerary."""
    meta, points, ways, arcs, zones = source
    if meta != book['map']:
        raise ValueError(f'Wrong map revision or bounds for {book["city"]}')
    review = book['access']
    omit = {zones[n] for n in review['omitComponents']}
    cuts = {w for decision in review['cuts'] for w in decision['ways']}
    assert cuts <= ways.keys()
    blocked = set()
    for area in review['exclusions']:
        left, bottom, right, top = area['bounds']
        blocked.update(n for n, (x,y) in points.items() if left <= x <= right and bottom <= y <= top)
    # At remote ticketed sites a mapped path can continue into unmarked
    # hills or a closed gate. In these components, retain only the edges
    # of the reviewed walks and their named approach paths. Elsewhere
    # keep public streets for planning.
    visits = {w['id']: w['legs'] for w in book['walks']}
    visits.update({p['id']: [p] for p in book['passages']})
    traced = defaultdict(set)
    for key in review.get('walkOnly', []):
        for leg in visits[key]:
            nodes = leg['nodes']
            zone = zones[nodes[0]]
            for a, b in zip(nodes, nodes[1:]):
                traced[zone].add((a, b))
                traced[zone].add((b, a))
    graph = defaultdict(list)
    selected = []
    for a,b,d,w in arcs:
        if a in blocked or b in blocked or w in cuts or zones[a] in omit:
            continue
        if zones[a] in traced and (a, b) not in traced[zones[a]]:
            continue
        selected.append((a,b,d,w))
        graph[a].append(b)
        graph[b].append(a)

    # An isolated, ticketed garden can be the most important walk in a
    # district. Keep even a very small component when it has a reviewed line.
    starts = {it['legs'][0]['nodes'][0] for it in book['walks']}
    starts.update(s['nodes'][0] for s in book['passages'])
    pins = set(book['approaches'].values())
    pins.update(s['node'] for s in book['alternate'].values())
    assert not starts - graph.keys(), ('Lost a starting point', starts - graph.keys())
    keep = set()
    while graph:
        queue = [next(iter(graph))]
        part = set()
        while queue:
            node = queue.pop()
            if node in graph:
                part.add(node)
                queue.extend(graph.pop(node))
        if not part.isdisjoint(starts) or len(part & pins) >= 2 or len(part) >= 1800:
            keep.update(part)
    return ({n:points[n] for n in keep}, ways, [e for e in selected if e[0] in keep])


def departures(arcs):
    # The signed one-based indices are valid only for this edition.
    adjacent = defaultdict(dict)
    for i,(a,b,dm,_) in enumerate(arcs, 1):
        if b not in adjacent[a] or dm < adjacent[a][b][0]:
            adjacent[a][b] = dm,i
            adjacent[b][a] = dm,-i
    return adjacent


def nearby(nodes, graph, limit=1100):
    """Network distance from a line to a street approach, in metres."""
    queue = [(0,n) for n in nodes]
    heapq.heapify(queue)
    dm = dict.fromkeys(nodes, 0)
    while queue:
        d,i = heapq.heappop(queue)
        if d != dm[i]:
            continue
        for j,(length,_) in graph[i].items():
            if d+length <= limit*10 and d+length < dm.get(j, float('inf')):
                dm[j] = d+length
                heapq.heappush(queue, (dm[j],j))
    return {n:d/10 for n,d in dm.items()}


def add_notices(net, code, ways, arcs):
    """One warning follows a physical crossing in either direction."""
    def notice(ids, text):
        edges = [i for i, (_, _, _, w) in enumerate(arcs, 1) if w in ids]
        matched = {arcs[i-1][3] for i in edges}
        if not edges or matched != ids:
            raise ValueError(f'Check {code} visitor access, missing ways {ids - matched}')
        net.setdefault('timed', []).append([edges, text])

    for selected, _, _, message in TIMED.get(code, ()):
        notice(selected, message)
    if code == 'ty':
        notice({207115906, 764680939, 764680940},
            'Sengakuji lists temple gate hours of 7 am to 4 pm. Check before entering. The memorial hall closes earlier.')
        notice({39683374, 87212811, 135233112, 146156133, 469908924, 469908931,
                138670842, 788740348},
            'Meiji Jingu opens around sunrise and closes around sunset. Check today’s gate times. Use the public paths and the pavement at the north entrance. After closing, stay outside the grounds.')
    if code == 'bj':
        notice({1122520014, 1448056497},
            'South moat. The path runs on the water side of the street. Use the marked crossings for Jingtai Road. Avoid the lower paths and underpass in heavy rain.')
        notice({1448001295},
            'South moat. Stay off the lower path during heavy rain or high water. Use a marked crossing for Grand View Garden.')
        notice({951781320, 724674919},
            'Performing arts centre. Check exterior path access and follow instructions at security checks. Leave extra time on performance days.')
        notice({302569523, 302569516},
            'Tuanjiehu Park. Check gate hours and bridge access. Use the marked crossings at Hujialou for Chaoyang Theatre.')
        notice({202361365},
            'Ritan Park. Check opening hours and the entrance on East Ritan Road. If closed, use the signed north entrance and start the loop inside.')
        notice({1390462585, 1390462586, 1390462587, 1390462590, 1390462591},
            'Panjiayuan is a working market. Use these aisles only during trading hours. Check the gates and follow the signs if stalls have moved.')
    if code == 'gz':
        notice({613714986, 613714987, 613714992},
            'Sun Yat-sen Memorial Hall. Check garden hours and use an open visitor gate. The hall itself has separate admission.')
    if code == 'sz':
        notice({815147468, 229037017, 822819716, 822819715, 776897370},
            'Use the steps and pedestrian underpass at Haibin to cross Binhe Boulevard. Check access and watch for vehicles on the shared lane. Avoid the underpass in heavy rain.')
        notice({1411990275, 1411990279, 1411990281, 1410521617},
            'Check the crossing and stairs between People’s Park and Honghu. Follow local signs and keep out of low paths during heavy rain.')
        notice({1409739714, 1409739715, 1409739744},
            'Check the Buji River steps and the underpass by Renmin Bridge. Avoid the low path during heavy rain or high water.')
    if code == 'bk':
        # Work on the exact gates and connectors. A trip along Rama I
        # on the pavement doesn't depend on the deck being open.
        notice({153126746},
            'The west end of Taksin Bridge has public stairs and a shared access lane. Check access before crossing and stay off the road decks.')
        notice({824773646},
            'Chao Phraya Sky Park lists 5 am to 8 pm. Check deck access and allow time for stairs.')
        notice({157513682, 157513704, 241868745, 1234791534},
            'Check public skywalk hours. Follow the pedestrian signs and stay outside station fare gates.')
        parks = {28326257, 1192722050, 32004175, 32004174, 197596246, 197849173, 1225168190,
                 1225168191, 1300001543, 1306709470, 1307866441, 1307866444, 1016751431, 1306729482}
        parks.update(w for w, t in ways.items() if t.get('name:en') == 'The Green Mile')
        notice(parks,
            'Lumphini and Benjakitti list 4:30 am to 10 pm. Check gates and elevated paths separately. Allow extra time for stairs.')
        notice({229982158, 229982160, 229982161, 229982162, 200759797,
                        381324339, 469083605, 1225027988, 604526889},
            'Chatuchak is a weekend market. Use the aisles only during trading hours. Check the gates and use the streets outside when closed.')
        notice({58418047, 58420350, 58418048, 1008076842, 1008076841, 659273346},
            'Rot Fai Park lists 4:30 am to 9 pm. Check adjoining garden hours separately. Use the walking side of shared paths.')
        notice({25507615, 25507634, 25507698},
            'Khlong Toei is a working market. Watch for wet floors and delivery vehicles. Stay on the public market streets.')
    if code == 'se':
        notice({w for _, _, _, w in arcs if '한양도성 순성길 4코스 인왕산' in ways[w].get('name', '')},
            'Check Inwangsan access. The ridge trail normally closes on Mondays, or on Tuesday after a Monday public holiday. Allow time for a steep hike and descent.')
        notice({596516315},
            'Jamsu is the low crossing below Banpo Bridge. Check for works and water closures before setting out. Never try to cross it in high water.')
        notice({156922847, 377289811, 773004584, 156922849},
            'The lower paths beside Cheonggyecheon can close in rain. Follow closure signs and leave by the nearest open stairs if water rises.')
        notice({270322121},
            'Seonyu Bridge is marked open 6 am to midnight. Follow any park closures or high water warnings.')
    if code == 'sg':
        # Use the same notice in suggestions and custom routes, even
        # where the walk runs backwards through a timed visitor gate.
        notice({640214562},
            'The west gate between HortPark and Kent Ridge is marked open 6 am to 11 pm. Check the gate before continuing.')
        notice({1352858891, 1352859403, 1352859404},
            'Mandai Boardwalk is open 7 am to 7 pm, last entry 6 pm. Allow 70 minutes for the main walk. Check the operator’s notices before entry.')
        gardens = {w for w, t in ways.items() if t.get('highway') == 'service' and
                   t.get('access') == 'private' and t.get('foot') == 'yes'}
        notice(gardens | {1118550477},
            'Check Botanic Gardens gates and any trail closures. The National Orchid Garden needs a separate ticket.')
    if code == 'tw':
        # Dadaocheng, Guoshun and Raohe. The line through the gate carries
        # the notice, including when used in reverse or as a side visit.
        notice({60787480, 383978071, 382623036},
            'This walk uses a flood gate. Check signs and river conditions before crossing. When water is high or gates are closed, stay on the city side.')


def compile_book(book, source):
    code = book['city']
    atlas = records(code)
    pins = {p['i']:(p['x'],p['y']) for p in atlas['rows']}
    coords, ways, arcs = streets(book, source)
    graph = departures(arcs)
    net, idx = pack(code, book['base'], coords, ways, arcs)
    add_notices(net, code, ways, arcs)
    sources = book['references']
    references = {k:[s['publisher'],s['title'],s['url']] for k,s in sources.items()}
    for pub,title,url in references.values():
        assert pub and title and url.startswith('https://'), url
    entries = book['walks'] + book['passages']
    assert len(entries) == len({w['id'] for w in entries})
    assert set(sources) == {k for w in entries for k in w['refs']}
    assert set(book['first']) <= {w['id'] for w in book['walks']}
    assert book['example'][0] in book['first'] and len(book['example']) == 3
    approaches = book['approaches']
    # A surveyed front entrance may lie further from the centre pin than
    # a service road behind a wall. Never expand the general snap radius.
    extended = book['access'].get('entrances', {})
    if extended:
        assert set(extended) <= approaches.keys()
        for k, entry in extended.items():
            # The south-facing gate on Baiyunguan Street is 189 m from
            # the temple pin. The closer west wall has no visitor entry.
            maximum = 190 if code == 'bj' and approaches[k] == 1679698999 else 180
            assert entry['reason'] and 160 < entry['limit'] <= maximum
        net['entranceLimits'] = {k:v['limit'] for k,v in extended.items()}
    for key,node in approaches.items():
        limit = net.get('entranceLimits', {}).get(key, 160)
        assert node in coords and distance(coords[node],pins[key]) <= limit, (key,node)
    assert not set(book['access']['unavailable']) & approaches.keys()
    assert set(book['access']['unavailable']) <= pins.keys()

    def section(part):
        grade = part['quality']
        assert grade in (1,2,3) and part['scene']
        assert (grade == 1) == (part['scene'] == 'link') == (not part['look']), part['title']
        assert part['title'] and len(part['nodes']) > 1
        row = {k:v for k,v in part.items() if k != 'nodes'}
        row['path'] = []
        for a,b in zip(part['nodes'],part['nodes'][1:]):
            if b not in graph[a]:
                raise ValueError(f'{code} {part["title"]} lost OSM link {a} to {b}')
            row['path'].append(graph[a][b][1])
        return row

    walks, passages = [], []
    for entry in entries:
        uid = entry['id']
        assert re.fullmatch('[a-z][a-z0-9-]*',uid), uid
        if 'legs' not in entry:
            assert entry['quality'] == 1 or entry['refs']
            assert len(set(entry['nodes'])) == len(entry['nodes'])
            passages.append(section(entry))
            continue
        assert len({sources[k]['family'] for k in entry['refs']}) >= 2, uid
        assert all(entry[k] for k in ('title','start','area','why','note')), uid
        line = []
        for leg in entry['legs']:
            assert leg['detail'] and leg['end'] and leg['nodes']
            if line:
                assert line.pop() == leg['nodes'][0], f'Gap in {uid}'
            line.extend(leg['nodes'])
        assert len(set(line)) == len(line) - int(line[0]==line[-1]), f'Backtracking in {uid}'
        assert any(leg['quality']>1 for leg in entry['legs'])
        near = nearby(line,graph)
        assert all(approaches[p] in near for p in entry['places']), uid
        walks.append(entry | dict(legs=[section(leg) for leg in entry['legs']]))
    # Planning speeds for sustained climbs and slow trails (metres/minute).
    # Compile by physical edge so custom paths, partial walks and reverse
    # traversals get the same allowance, even where two walks overlap.
    by_id = {w['id']:w for w in walks}
    pace = {}
    for uid, speeds in book.get('pace', {}).items():
        legs = by_id[uid]['legs']
        if isinstance(speeds, int):
            speeds = [speeds]*len(legs)
        assert len(speeds)==len(legs), uid
        for speed, leg in zip(speeds, legs):
            assert isinstance(speed, int) and 10 <= speed <= 70, uid
            for edge in leg['path']:
                i = abs(edge)
                pace[i] = min(speed, pace.get(i, 70))
    net['stairPace'] = 35
    net['pace'] = [[speed, sorted(k for k,v in pace.items() if v==speed)]
                   for speed in sorted(set(pace.values())) if speed < 70]

    alternate = {}
    for key, alt in book['alternate'].items():
        assert alt['name'] and alt['note'] and alt['node'] != approaches[key]
        assert distance(pins[key],coords[alt['node']]) <= 160.5
        alternate[key] = alt | dict(node=idx[alt['node']])
    notes = {idx[n]:item['note'] for item in book['access']['separate'] for n in item['nodes']}
    net.update(walks=walks, passages=passages, references=references,
               approaches={key:idx[n] for key,n in approaches.items()}, alternate=alternate,
               unavailable=book['access']['unavailable'], componentNotes=notes,
               coverage=book['coverage'], first=book['first'], example=book['example'],
               camera=book['camera'], updated=book['map']['timestamp'][:10],
               attribution=CREDIT, license=LICENSE)
    return net


def output(net, path):
    raw = json.dumps(net, ensure_ascii=False, separators=(',',':'), allow_nan=False).encode()
    encoded = gzip.compress(raw, compresslevel=8, mtime=0)
    path.write_bytes(encoded)
    print(f'{net["city"]}  {len(net["walks"])} walks, {len(net["passages"])} passages, '
          f'{len(net["nodes"])//2:,} nodes, {len(encoded):,} bytes  {hashlib.sha256(raw).hexdigest()}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('codes', nargs='+', help='One or more city codes with a book in walks/books')
    parser.add_argument('--cache', type=Path, required=True, help='Output directory of extract.py')
    parser.add_argument('--output', type=Path, default=ROOT/'data')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for code in args.codes:
        if not re.fullmatch('[a-z]{2}',code):
            parser.error('Expected a two-letter atlas code')
        book = json.loads((BOOKS / f'{code}.json').read_text(encoding='utf8'))
        assert book['city'] == code
        net = compile_book(book,street_graph(code,args.cache))
        output(net,args.output / f'walks-{code}.bin')


if __name__ == '__main__':
    main()
