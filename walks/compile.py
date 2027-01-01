"""Make the optional offline Shanghai walking network from OpenStreetMap."""
import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
import heapq
import json
from pathlib import Path

from passages import PASSAGES
from shanghai import ALONG, APPROACHES, OTHER_APPROACHES, PATH_NAMES, SCENES, TOWNS, WALKS
from streets import BOX, components, distance, flags, load

ROOT = Path(__file__).resolve().parent.parent
BASE = (121.48, 31.22)


def shortest(graph, start, end):
    queue, cost, parent = [(0, start)], {start: 0}, {}
    while queue:
        d, node = heapq.heappop(queue)
        if d != cost[node]:
            continue
        if node == end:
            path = []
            while node != start:
                node, arc = parent[node]
                path.append(arc)
            return path[::-1]
        for neighbor, length, arc in graph[node]:
            if d + length < cost.get(neighbor, float('inf')):
                cost[neighbor] = d + length
                parent[neighbor] = node, arc
                heapq.heappush(queue, (cost[neighbor], neighbor))
    raise ValueError(f'No public connection between OSM nodes {start} and {end}')


def compile_network(points, ways):
    # All links have two valid pedestrian directions. IDs are one-based
    # for arcs, so a negative sign represents reversing a particular arc.
    node_ids, nodes, edges, graph = {}, [], [], defaultdict(list)
    names, name_ids = [], {}
    for node in sorted(points):
        node_ids[node] = len(nodes) // 2
        x, y = points[node]
        nodes.extend([round((x - BASE[0]) * 100000), round((y - BASE[1]) * 100000)])
    for _, path, tags in ways:
        name = tags.get('name:en') or tags.get('name', '')
        if name not in name_ids:
            name_ids[name] = len(names)
            names.append(name)
        mode = (name_ids[name] << 5) | flags(tags)
        for u, v in zip(path, path[1:]):
            length = distance(points[u], points[v])
            if u == v:
                continue
            edges.extend([node_ids[u], node_ids[v], max(1, round(length * 10)), mode])
            idx = len(edges) // 4
            graph[u].append((v, length, idx))
            graph[v].append((u, length, -idx))
    return dict(base=BASE, nodes=nodes, edges=edges, names=names), node_ids, graph


def compile_book(network, index, graph):
    refs = json.loads((ROOT / 'walks/sources.json').read_text(encoding='utf8'))
    entries = WALKS + PASSAGES
    assert len(entries) == len({item['id'] for item in entries})
    assert set(refs) == {ref for entry in entries for ref in entry['refs']}
    assert set(PATH_NAMES) <= set(SCENES) == set(ALONG)
    assert all(link.startswith('https://') for _, _, link in refs.values())
    assert len(ALONG) == len(WALKS) and set(ALONG) == {w['id'] for w in WALKS}
    atlas = json.loads(gzip.decompress((ROOT / 'data/atlas.bin').read_bytes()))['cities']['sh']
    known = {p['i'] for p in atlas['rows']}
    assert all('sh-' + key in known for ids in ALONG.values() for key in ids.split())
    assert all('sh-' + key in known for key in APPROACHES.keys() | OTHER_APPROACHES.keys())
    output = []
    edges = network['edges']

    def destination(arc):
        return edges[(abs(arc) - 1) * 4 + int(arc > 0)]

    for item in WALKS:
        scenes = SCENES[item['id']].split()
        path_names = PATH_NAMES.get(item['id'], [None] * len(scenes))
        assert len(scenes) == len(item['legs']) == len(path_names), item['id']
        node, start = item['start']
        first = node
        seen, steps = {index[node]}, []
        for i, step in enumerate(item['legs']):
            assert (scenes[i] == 'link') == (step['quality'] == 1), step['title']
            path = []
            for target in step['via']:
                path += shortest(graph, node, target)
                node = target
            assert path, (item['id'], step['title'])
            for j, arc in enumerate(path):
                v = destination(arc)
                if v in seen:
                    closes_loop = (v == index[first] and i + 1 == len(item['legs']) and j + 1 == len(path))
                    if not closes_loop:
                        raise ValueError(f'Unintended backtracking on {item["id"]} at {step["title"]}')
                seen.add(v)
            record = {k: v for k, v in step.items() if k != 'via'}
            if path_names[i]:
                record['street'] = path_names[i]
            steps.append(record | dict(path=path, scene=scenes[i]))
        output.append(item | dict(start=start, legs=steps,
                                  places=['sh-' + key for key in ALONG[item['id']].split()]))
    passages = []
    for item in PASSAGES:
        anchors = item['nodes']
        path = []
        for a, b in zip(anchors, anchors[1:]):
            path += shortest(graph, a, b)
        visited = {index[anchors[0]], *map(destination, path)}
        if not path or len(visited) != len(path) + 1:
            raise ValueError(f'Empty or repeated path on {item["id"]}')
        passages.append({k: v for k, v in item.items() if k != 'nodes'} | dict(path=path))
    network.update(
        city='sh', version=1, walks=output, passages=passages, references=refs,
        approaches={'sh-' + uid: index[node] for uid, node in APPROACHES.items()},
        alternate={'sh-' + uid: dict(node=index[node], name=name, note=note)
                   for uid, (node, name, note) in OTHER_APPROACHES.items()},
        attribution='© OpenStreetMap contributors · https://www.openstreetmap.org/copyright',
        license='Open Database License 1.0 · https://opendatacommons.org/licenses/odbl/1-0/',
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pbf', type=Path, help='Shanghai .osm.pbf from Geofabrik')
    ap.add_argument('-o', '--output', type=Path, default=ROOT / 'data/walks-sh.bin')
    ap.add_argument('--cache', type=Path, help='Optional empty cache directory per input revision')
    args = ap.parse_args()
    if args.cache:
        args.cache.mkdir(parents=True, exist_ok=True)
    coords, ways = {}, []
    for i, bounds in enumerate([BOX, *TOWNS]):
        cached = args.cache / ('central.gz' if not i else f'town{i}.gz') if args.cache else None
        pts, parts = components(*load(args.pbf, bounds, cached), count=1 if i else 2)
        assert not coords.keys() & pts.keys()
        coords.update(pts)
        ways.extend(parts)
    network, index, graph = compile_network(coords, ways)
    compile_book(network, index, graph)
    raw = json.dumps(network, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()
    encoded = gzip.compress(raw, compresslevel=9, mtime=0)
    args.output.write_bytes(encoded)
    print('Uncompressed SHA-256 for app/walks.js', sha256(raw).hexdigest())
    print(f'{len(index):,} junctions and shape points · {len(network["edges"]) // 4:,} edges · '
          f'{len(network["walks"])} walks · {len(network["passages"])} short stretches · {len(raw):,} → {len(encoded):,} bytes')


if __name__ == '__main__':
    main()
