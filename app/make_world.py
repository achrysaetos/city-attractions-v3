"""Build the globe's vector layer from public-domain Natural Earth 1:50m GeoJSON.

Optional maintenance tool. The web and standalone builds use the checked-in
world-data.js directly. Input is the unmodified set of five ne_50m_*.geojson
files, as served by Natural Earth or converted from their shapefiles by ogr2ogr.
Requires Shapely 2.1 or later. Run python3 app/make_world.py <source-directory>.
The 1:50m files are land, geography_regions_polys, lakes, rivers_lake_centerlines
and admin_0_boundary_lines_land, each prefixed with ne_50m_.
Source https://www.naturalearthdata.com/downloads/50m-physical-vectors/
Borders https://www.naturalearthdata.com/downloads/50m-cultural-vectors/
"""

import argparse
import base64
import json
from pathlib import Path

import shapely as geo
from shapely.geometry import shape


def pieces(geometry):
    if hasattr(geometry, 'geoms'):
        for sub in geometry.geoms:
            yield from pieces(sub)
    elif not geometry.is_empty:
        yield geometry


def features(root, name, accept=lambda _: True):
    data = json.loads((root / f'ne_50m_{name}.geojson').read_text(encoding='utf-8'))
    for feature in data['features']:
        if feature['geometry'] and accept({k.lower(): v for k, v in feature['properties'].items()}):
            yield from pieces(shape(feature['geometry']))


def simplify(items, area, tolerance):
    result = []
    for item in items:
        if item.area < area:
            continue
        for g in pieces(geo.make_valid(item.simplify(tolerance, preserve_topology=False))):
            if g.area >= area:
                result.append(g)
    return result


def layers(root):
    # Draw contiguous land separately from borders so coasts don't get outlines.
    land = simplify(features(root, 'land'), .022, .048)
    yield land
    ranges = features(root, 'geography_regions_polys', lambda f: f['featurecla'] == 'Range/mtn')
    # These polygons locate broad named ranges. Mark the core of each as a
    # small rounded accent so the full extent doesn't look like a boundary.
    accents = []
    for p in simplify(ranges, 1, .06):
        axis = geo.maximum_inscribed_circle(p, tolerance=.06)
        width = min(axis.length, 1.25)
        center = geo.Point(axis.coords[0])
        core = p.buffer(-width * .67).intersection(center.buffer(width))
        accents.append(core.buffer(.21 * width))
    hills = geo.union_all(accents)
    clipped = hills.intersection(geo.union_all([p for p in land if p.area > .3]))
    yield simplify(pieces(clipped), .09, .07)
    yield simplify(features(root, 'lakes'), .10, .048)
    borders = features(root, 'admin_0_boundary_lines_land')
    yield [p.simplify(.065) for p in borders if p.length > .15]
    rivers = features(root, 'rivers_lake_centerlines',
                      lambda f: f['featurecla'] == 'River' and f['scalerank'] <= 4)
    yield [p.simplify(.065) for p in rivers if p.length > 1.7]


def tiles(shapes, area):
    # Small patches admit a cheap spherical visibility test at draw time. Limit
    # long edges so neighboring tiles meet exactly, including at the date line.
    index = geo.STRtree(shapes)
    size = 10
    for y in range(-90, 90, size):
        for x in range(-180, 180, size):
            box = geo.box(x, y, x + size, y + size)
            paths = []
            for i in sorted(index.query(box)):
                for piece in pieces(box.intersection(shapes[i])):
                    if area and piece.geom_type == 'Polygon':
                        p = geo.orient_polygons(piece)
                        paths.extend([p.exterior, *p.interiors])
                    if not area and piece.geom_type == 'LineString':
                        paths.append(piece)
            if paths:
                yield x + 5, y + 5, paths


def pack(source):
    data = bytearray()

    def unsigned(n):
        while n > 127:
            data.append(128 | (n & 127))
            n >>= 7
        data.append(n)

    def delta(n):
        unsigned(n * 2 if n >= 0 else -2 * n - 1)

    for layer, shapes in enumerate(layers(source)):
        area = layer < 3
        patches = list(tiles(shapes, area))
        unsigned(len(patches))
        for lon, lat, paths in patches:
            delta(lon)
            delta(lat)
            unsigned(len(paths))
            for path in paths:
                coords = list(path.segmentize(1).coords)
                if area:
                    coords.pop()
                unsigned(len(coords))
                x, y = lon * 100, lat * 100
                for pt in coords:
                    u, v = round(pt[0] * 100), round(pt[1] * 100)
                    delta(u - x)
                    delta(v - y)
                    x, y = u, v
    return base64.b64encode(data).decode('ascii')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    encoded = pack(parser.parse_args().source)
    Path(__file__).with_name('world-data.js').write_text(
        '// Public-domain Natural Earth 1:50m. https://www.naturalearthdata.com/\n'
        '// Land, ranges, lakes, national boundaries and rivers. Generated by make_world.py.\n'
        f"const worldVectors = '{encoded}';\n", encoding='utf-8')
