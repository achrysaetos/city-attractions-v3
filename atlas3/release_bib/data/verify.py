"""Verify the packaged controls, links and necessary rating tests using only the standard library."""
from collections import Counter, defaultdict
import csv
import hashlib
import math
from pathlib import Path

folder = Path(__file__).resolve().parent

def require(ok, detail):
    if not ok:
        raise ValueError(detail)

def read(name):
    with (folder / ('Bib-' + name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        require(None not in row and None not in row.values(), name + ' malformed record')
        require(all(not v.lstrip().startswith(('=', '+', '-', '@', '＝', '＋', '－', '＠')) for v in row.values()), name + ' unsafe cell')
    return rows

def compute():
    manifest = (folder / 'checksums.sha256').read_text(encoding='utf-8').splitlines()
    files = {p.name for p in folder.glob('Bib-*.csv')} | {'README.md', 'verify.py'}
    require({line.split('  ', 1)[1] for line in manifest} == files, 'Incomplete checksum list')
    for line in manifest:
        digest, filename = line.split('  ', 1)
        require(hashlib.sha256((folder / filename).read_bytes()).hexdigest() == digest, filename + ' changed')
    reviews = read('review')
    tests = {r['Test ID']:r for r in reviews}
    require(len(tests) == len(reviews) == 203, 'Control count or duplicates')
    require(len({r['Michelin ID'] for r in reviews}) == 203, 'Duplicate Michelin ID')
    require(Counter(r['Original match'] for r in reviews) == dict(direct=83, gap=114, possible=3, related=3), 'Control breakdown')
    require(sum(bool(r['Original selected ID']) for r in reviews) == 9, 'Original selection count')
    require(not read('additions') and all(r['New admission'] == 'No' for r in reviews), 'Unexpected addition')
    for name, expected, check in [('remaps', 5, True), ('unresolved', 115, False)]:
        subset = [r for r in reviews if r['Original match'] != 'direct' and (r['Recheck'] == 'Proposed branch match') == check]
        require(len(subset) == expected and subset == read(name), name + ' subset mismatch')
    pairs, mentions = defaultdict(list), defaultdict(list)
    for table, collection, key in [('pairs', pairs, 'Evidence ID'), ('context', mentions, 'Mention ID')]:
        for row in read(table):
            test = row['Test ID']
            require(test in tests and all(row[f] == tests[test][f] for f in ('Entry','City')), 'Mismatched name ' + test)
            require(row[key].startswith(test[:2] + '-'), 'Cross-city link ' + test)
            collection[test].append(row)
    thresholds = {(r['City'],r['Route']):r for r in read('thresholds')}
    require(len(thresholds) == 12, 'Thresholds')
    for test, row in tests.items():
        require(row['Evidence ID list'] == ' | '.join(r['Evidence ID'] for r in pairs[test]), 'Pair link ' + test)
        require(row['Mention ID list'] == ' | '.join(r['Mention ID'] for r in mentions[test]), 'Guide link ' + test)
        require((row['Recheck'] == 'Proposed branch match') == any(p['Evidence role'] == 'Proposed branch match' for p in pairs[test]), 'Proposal mismatch ' + test)
        if row['Map latitude']:
            lat, lon = float(row['Michelin latitude']), float(row['Michelin longitude'])
            d = math.hypot(lat-float(row['Map latitude']), (lon-float(row['Map longitude']))*math.cos(math.radians(lat))) * 111195
            require(round(d) == int(row['Approximate metres from Michelin']), 'Map distance ' + test)
        if row['Original match'] == 'direct':
            require(row['Original candidate ID'] and not pairs[test], 'Original ID ' + test)
            continue
        panels = []
        for p in pairs[test]:
            if p['Evidence role'] in ('Different outlet', 'Location only'):
                continue
            r, v = float(p['Stars']), int(p['Count'])
            require(0 < r <= 5 and v > 0 and p['Rating or location page'].startswith('https://'), 'Invalid panel ' + test)
            panels.append((r, v, p['Source'].split(' via ')[0]))
        for route in ('Standard', 'Wide', 'Exceptional', 'Agreement'):
            t = thresholds[row['City'],route]
            if not any(r >= float(t['Lead star minimum']) and n >= int(t['Count minimum']) for r,n,s in panels):
                continue
            if route == 'Agreement':
                qualifying = {s for r,n,s in panels if r >= float(t['Two-platform rating minimum']) and n >= int(t['Count required on each'])}
                if len(qualifying) < 2:
                    continue
            raise ValueError('Review a possible numerical pass for ' + test)
    print('Verified 203 controls, 83 original direct links, 9 original selections, 5 proposed remaps, 115 unresolved and 0 additions.')

if __name__ == '__main__':
    compute()
