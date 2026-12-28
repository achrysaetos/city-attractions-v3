"""Check the discovery archive offline. Optionally reconstruct a new working copy."""
from pathlib import Path, PurePosixPath
from collections import Counter
import argparse
import csv
import hashlib
import json
import re
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PACKS = ('observations', 'leads', 'screening', 'sources', 'earlier')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(blob):
    return hashlib.sha256(blob).hexdigest()


def safe_name(name):
    p = PurePosixPath(name)
    require(p.parts and p.parts[0] in {'atlas3', 'atlas2', 'research'}
            and '..' not in p.parts and str(p) == name
            and '\\' not in name and ':' not in name, name)
    return name


def verify(restore=None):
    for line in (HERE / 'SHA256SUMS.txt').read_text(encoding='ascii').splitlines():
        digest, name = line.split('  ', 1)
        require(Path(name).name == name, name)
        with (HERE / name).open('rb') as f:
            h = hashlib.sha256()
            for chunk in iter(lambda: f.read(1024**2), b''):
                h.update(chunk)
            require(h.hexdigest() == digest, name)
    indexed = set()
    unique = total_changes = 0
    raw = Counter()
    if restore:
        restore.mkdir(parents=True, exist_ok=False)
    for stem in PACKS:
        with (HERE / (stem + '.csv')).open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
        with ZipFile(HERE / (stem + '.zip')) as z:
            members = set(z.namelist())
            require(len(members) == len(z.namelist()), stem + ' duplicate member')
            require(members == {r['ZIP member'] for r in rows}, stem + ' missing or unindexed member')
            checked = {}
            for r in rows:
                src = safe_name(r['Original path'])
                member = safe_name(r['ZIP member'])
                require(src not in indexed, 'Duplicate input ' + src)
                indexed.add(src)
                if src.endswith('.json') and src.split('/')[1] == 'raw':
                    raw[src.split('/')[0]] += 1
                if member not in checked:
                    b = z.read(member)
                    checked[member] = (sha256(b), len(b))
                    if member.endswith('.json'):
                        json.loads(b)
                require(checked[member] == (r['SHA256'], int(r['Bytes'])), src)
                require(re.fullmatch('[0-9a-f]{64}', r['Original SHA256']), src)
                require((r['SHA256'] != r['Original SHA256']) == bool(r['Changes']), src)
                total_changes += bool(r['Changes'])
                if restore:
                    target = restore / src
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open('xb') as f:
                        f.write(z.read(member))
            unique += len(members)
            print(f'{stem:15} {len(rows):6,} original paths, {len(members):6,} ZIP members')
    require(raw == {'atlas3': 4225, 'atlas2': 11153, 'research': 10101}, str(raw))
    print(f'Checked {len(indexed):,} paths, {unique:,} ZIP members, {total_changes:,} documented changes.')
    print(f'All {sum(raw.values()):,} JSON paths in the three raw observation folders are indexed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore', type=Path, metavar='NEW_DIRECTORY',
                        help='write one copy per original path, keeping the published redactions')
    verify(parser.parse_args().restore)

