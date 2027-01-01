"""Filter an OSM extract into a conservative outdoor walking network.

Keep explicit junctions and mapped road bends. A mapped street is a planning
corridor, not a representation of its individual pavement or safe crossings.
"""
from collections import defaultdict
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
import gzip
import json

# Central Shanghai, including the river neighborhoods and the universities.
BOX = (121.380, 31.135, 121.575, 31.320)
PATHS = {'footway', 'pedestrian', 'path', 'steps'}
STREETS = {'living_street', 'residential', 'tertiary', 'unclassified', 'secondary', 'primary'}
PUBLIC = {'yes', 'designated', 'public'}
FOOT, STAIRS, ARTERIAL, BRIDGE, CROSSING = 1, 2, 4, 8, 16


def distance(a, b):
    """Metres between WGS84 (longitude, latitude) pairs."""
    lon, lat = map(radians, a)
    lon2, lat2 = map(radians, b)
    return 12742017.6 * asin(min(1, sqrt(sin((lat - lat2) / 2) ** 2
                                       + cos(lat) * cos(lat2) * sin((lon - lon2) / 2) ** 2)))


def restricted(tags):
    return (tags.get('foot', 'yes') not in PUBLIC or tags.get('access', 'yes') not in PUBLIC
            or any(tags.get(k) for k in ('foot:conditional', 'access:conditional', 'opening_hours'))
            or tags.get('indoor', 'no') != 'no' or tags.get('construction', 'no') != 'no'
            or tags.get('locked') == 'yes')


def blocked(tags):
    return restricted(tags) or tags.get('barrier', 'no') not in {
        'no', 'bollard', 'cycle_barrier', 'kerb',
    } or tags.get('highway') in ('construction', 'motorway_junction')


def eligible(tags, *, reviewed=False, clipped=False):
    h = tags.get('highway')
    shared = reviewed and h == 'cycleway' and tags.get('foot') in PUBLIC
    if not (h in PATHS | STREETS or shared or (clipped and h == 'service')) or restricted(tags):
        return False
    if tags.get('tunnel', 'no') != 'no':
        return False
    if tags.get('area') == 'yes' and not (clipped and h == 'pedestrian'):
        return False
    if tags.get('sidewalk') in ('no', 'none') or tags.get('motorroad') == 'yes':
        return False
    if tags.get('oneway:foot', 'no') not in ('no', '0', 'false'):
        return False
    if tags.get('conveying', 'no') != 'no' or tags.get('access:foot', 'yes') not in PUBLIC:
        return False
    if h in STREETS:
        # Unnamed access roads often lead into apartment compounds.
        if not tags.get('name') and tags.get('foot') not in PUBLIC:
            if not (reviewed and h == 'living_street'):
                return False
        if tags.get('bridge', 'no') != 'no' and h == 'primary':
            return (tags.get('foot') in PUBLIC or tags.get('sidewalk') in ('both', 'left', 'right', 'yes')
                    or tags.get('name') in ('外白渡桥', '乍浦路桥', '四川路桥', '河南路桥', '福建路桥',
                                            '西藏路桥', '浙江路桥', '成都路桥', '新闸桥', '北京东路桥'))
    return True


def flags(tags):
    h = tags['highway']
    return (FOOT * (h in PATHS or h == 'cycleway') | STAIRS * (h == 'steps')
            | ARTERIAL * (h in ('primary', 'secondary')) | BRIDGE * (tags.get('bridge', 'no') != 'no')
            | CROSSING * (tags.get('footway') == 'crossing'))


def read_pbf(file, bounds=BOX, *, paths=None, segments=None, foot_gates=()):
    import osmium

    left, bottom, right, top = bounds
    bans = set()
    seq = osmium.FileProcessor(str(file)).with_locations().with_filter(osmium.filter.EmptyTagFilter())
    ways, coords = [], {}
    for feature in seq:
        if feature.is_node():
            if (feature.location.valid() and left <= feature.location.lon <= right
                    and bottom <= feature.location.lat <= top and blocked(feature.tags)):
                t = feature.tags
                allow = (feature.id in foot_gates and t.get('barrier') == 'gate'
                         and t.get('foot') in PUBLIC and not restricted(t)
                         and t.get('highway') not in ('construction', 'motorway_junction'))
                if not allow:
                    bans.add(feature.id)
        if not feature.is_way() or not feature.tags.get('highway'):
            continue
        if paths is not None and feature.id not in paths:
            continue
        clip = (segments or {}).get(feature.id)
        if not eligible(feature.tags, reviewed=paths is not None, clipped=bool(clip)):
            continue
        ids = []
        for point in feature.nodes:
            if clip and not ids and point.ref != clip[0]:
                continue
            if (point.ref in bans or not point.location.valid()
                    or not (left <= point.lon <= right and bottom <= point.lat <= top)):
                if len(ids) > 1:
                    ways.append((feature.id, ids, dict(feature.tags)))
                ids = []
                continue
            coords[point.ref] = (point.lon, point.lat)
            if not ids or ids[-1] != point.ref:
                ids.append(point.ref)
            if clip and point.ref == clip[1]:
                break
        if clip:
            assert ids and (ids[0], ids[-1]) == clip, feature.id
        if len(ids) > 1:
            ways.append((feature.id, ids, dict(feature.tags)))
    return coords, ways


def load(file, bounds=BOX, cache=None, *, paths=None, segments=None, foot_gates=()):
    if cache and Path(cache).exists():
        with gzip.open(cache, 'rt') as fh:
            points, ways = json.load(fh)
            return {int(n): tuple(pt) for n, pt in points.items()}, ways
    points, ways = read_pbf(file, bounds, paths=paths, segments=segments, foot_gates=foot_gates)
    if cache:
        with gzip.open(cache, 'wt', encoding='utf-8', compresslevel=4) as fh:
            json.dump([points, ways], fh, ensure_ascii=False, separators=(',', ':'))
    return points, ways


def components(points, ways, count=1):
    """Restrict suggestions to the connected public street network."""
    neighbors = defaultdict(list)
    for _, nodes, _ in ways:
        for a, b in zip(nodes, nodes[1:]):
            neighbors[a].append(b)
            neighbors[b].append(a)
    parts = []
    while neighbors:
        reached = set()
        queue = [next(iter(neighbors))]
        while queue:
            node = queue.pop()
            if node not in reached:
                reached.add(node)
                queue.extend(neighbors.pop(node))
        parts.append(reached)
    use = set().union(*sorted(parts, key=len, reverse=True)[:count])
    return ({n: p for n, p in points.items() if n in use},
            [w for w in ways if w[1][0] in use])
