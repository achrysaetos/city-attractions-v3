#!/usr/bin/env python3
"""Build or verify City Atlas with standard Python and SQLite. No network required."""
import argparse
import ast
import csv
from collections import Counter, defaultdict
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
import zlib

REVISION = '6c3bf4efc1d7c8d4bb91bec7ffe8bf76df063339'
RELEASE = 'atlas3/delivery/City-Atlas/'
OUTPUT = 'outputs/five-category-atlas/'
PACKS = ('observations', 'leads', 'screening', 'sources', 'earlier')
CITY_TOTALS = {'Shanghai':148, 'Tokyo':368, 'Kyoto':196, 'Osaka':116, 'Shenzhen':56,
               'Beijing':162, 'Taipei':197, 'Hong Kong':165, 'Singapore':271}
ALLOWED = {'Areas','Sights','Food & Drink','Shops','Experiences'}
csv.field_size_limit(100_000_000)

def check(value, message):
    if not value:
        raise ValueError(message)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(',',':'), allow_nan=False)

def ident(x):
    return '"' + x.replace('"','""') + '"'

def snake(x):
    x = re.sub('[^a-z0-9]+', '_', x.casefold()).strip('_')
    return 'at_' + x if x[:1].isdigit() else x

def read_csv(b):
    return csv.reader(io.StringIO(b.decode('utf-8-sig'), newline=''), strict=True)

def split_links(s):
    return [v.strip() for v in (s or '').split('|') if v.strip()]

class Snapshot:
    """Read the exact data commit without checking out or executing its code."""
    def __init__(self, repo):
        self.git = ['git','-C',str(repo)]
        self.tree = {}
        listing = subprocess.check_output(self.git+['ls-tree','-rlz',REVISION])
        for line in listing.rstrip(b'\0').decode().split('\0'):
            info, name = line.split('\t',1)
            mode, typ, oid, size = info.split()
            check(typ=='blob' and mode=='100644', 'Unexpected file type '+name)
            self.tree[name] = (oid,int(size))
        check(len(self.tree)==4037, 'Incorrect snapshot')
        self.proc = subprocess.Popen(self.git+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)

    def read(self,name):
        oid, size = self.tree[name]
        self.proc.stdin.write((oid+'\n').encode())
        self.proc.stdin.flush()
        info = self.proc.stdout.readline().decode().split()
        check(info == [oid,'blob',str(size)], name)
        value = self.proc.stdout.read(size)
        check(len(value)==size and self.proc.stdout.read(1)==b'\n', 'Truncated '+name)
        return value

    def __enter__(self):
        return self

    def __exit__(self,*exc):
        self.proc.stdin.close()
        self.proc.stdout.close()
        check(self.proc.wait()==0,'Git read error')

# Explicit keys are important. Excluded and closed listings can have no decision.
# All source columns are kept. Numeric measurements are typed and blank cells become null.
TABLES = {
    'Guides/Sources':('cities','city'),
    'Evidence/Decisions':('candidates','candidate_id'),
    'Places':('places','atlas_id'),
    'Evidence/All-listings':('listings','source_id'),
    'Guides/Register':('guides','guide_id'),
    'Guides/Choices':('guide_assessments','comparison_id'),
    'Guides/Name-groups':('name_groups','name_id'),
    'Guides/Mentions':('mentions','mention_id'),
    'Guides/Article-links':('guide_links','comparison_id guide_id'),
    'Guides/Cautions':('guide_cautions','caution_id'),
    'Checks/Search-leads':('search_leads','lead_id'),
    'Outings':('outing_stops','city outing stop'),
    'Area-notes':('area_notes',''),
    'Checks/Admission-thresholds':('admission_rules','city category route'),
}
# Exact numeric fields only. Identifiers, original displays, dates and codes stay text.
INTS = set("""city_rank category_rank evidence_rank distinctiveness payoff straight_line_metres
lead_count platforms supporting_platforms rank_at_20_for_volume
rank_at_70_for_volume straight_line_metres_to_reference_station guide_matches publisher_groups
published_rank platform_count count mentions area_mentions sight_mentions food_and_drink_mentions
shop_mentions experience_mentions original_pick_links revised_pick_links original_rank revised_rank
original_register_articles original_articles revised_articles revised_families guide_articles
guide_mentions reference_mentions guide_families proposal_count assessed_proposal_rank outing stop
metres_from_previous_pin total_straight_line_metres articles count_minimum count_required_on_each""".split())
REALS = set("""latitude longitude start_latitude start_longitude lead_stars combined_stars
adjusted_stars evidence_index city_reference rating_points volume_points agreement_points
stars listed_latitude listed_longitude top_search_score lead_star_minimum combined_minimum
two_platform_rating_minimum category_floor_for_index""".split())
REFS = {
    'city':('cities','city'), 'candidate_id':('candidates','candidate_id'),
    'atlas_id':('places','atlas_id'), 'guide_id':('guides','guide_id'),
    'comparison_id':('guide_assessments','comparison_id'), 'name_id':('name_groups','name_id'),
}
EXTRA = {
    'cities':['unique(code)'],
    'places':['foreign key(atlas_id) references candidates(candidate_id)',
              'unique(city,city_rank)', 'unique(city,category,category_rank)',
              'check(city_rank between 1 and 500)'],
    'listings':['foreign key(candidate_id) references candidate_keys(candidate_id)'],
    'candidates':['foreign key(candidate_id) references candidate_keys(candidate_id)'],
}
BASE_SCHEMA = """
create table metadata(key text primary key, value text not null);
create table candidate_keys(
    candidate_id text primary key, city text not null references cities(city),
    has_decision integer not null check(has_decision in (0,1))
);
create table datasets(
    file text primary key, target text not null, rows integer not null,
    headings text not null, columns_json text not null, sha256 text not null
);
create table study_rows(
    file text not null references datasets(file), row_number integer not null,
    fields text not null check(json_valid(fields)), primary key(file,row_number)
) without rowid;
create table discovery_files(
    path text primary key, series text not null, topic text not null, member text not null,
    url text, observed text, source_sha256 text not null, changes text,
    sha256 text not null references documents(sha256)
);
create table documents(
    sha256 text primary key, bytes integer not null, encoding text not null,
    content not null, check(encoding in ('utf8','zlib','binary'))
);
create table repository_files(
    path text primary key, git_blob text not null, bytes integer not null, sha256 text not null,
    embedded integer not null check(embedded in (0,1))
);
create table edition_files(
    edition text not null, path text not null, sha256 text not null references documents(sha256),
    primary key(edition,path)
);
create table second_look(
    case_number integer primary key, city text not null references cities(city),
    candidate_id text references candidates(candidate_id), name text not null, local_name text,
    location text, category text, why_visit text, rationale text,
    latitude real not null, longitude real not null
);
create table second_look_sources(
    case_number integer not null references second_look(case_number), source_number integer not null,
    title text not null, url text not null, guide_id text references guides(guide_id),
    primary key(case_number,source_number)
);
"""

def col_type(table, name):
    if table == 'area_notes' and name in ('articles','count'):
        return 'TEXT'
    return 'INTEGER' if name in INTS else 'REAL' if name in REALS else 'TEXT'

def coerce(value, kind):
    if value == '':
        return None
    if kind=='INTEGER':
        return int(value)
    if kind=='REAL':
        return float(value)
    return value

def create_table(c, t, cols, keys):
    defs = []
    for k in cols:
        typ = col_type(t,k)
        d = ident(k)+' '+typ
        if k in keys or k=='city':
            d += ' not null'
        if k in REFS and k not in keys and not (t=='listings' and k=='candidate_id'):
            a,b = REFS[k]
            if a!=t:
                d += f' references {a}({b})'
        defs.append(d)
    if keys:
        defs.append('primary key('+','.join(map(ident,keys))+')')
    if t=='guide_links':
        defs.extend(['foreign key(comparison_id) references guide_assessments(comparison_id)',
                     'foreign key(guide_id) references guides(guide_id)'])
    if t=='outing_stops':
        defs.append('foreign key(city) references cities(city)')
    defs += EXTRA.get(t,[])
    c.execute('create table '+ident(t)+'('+','.join(defs)+')')

def load_tables(c, src):
    keys = {}
    for x in csv.DictReader(io.StringIO(src.read(RELEASE+'Evidence/All-listings.csv').decode('utf-8-sig'),newline='')):
        check(keys.setdefault(x['Candidate ID'],x['City'])==x['City'],'Inconsistent candidate key')
    ids = {x[0] for x in list(read_csv(src.read(RELEASE+'Evidence/Decisions.csv')))[1:]}
    check(ids <= keys.keys(),'A candidate has no identifier in the listing archive')
    other = [p[len(RELEASE):-4] for p in src.tree if p.startswith(RELEASE) and p.endswith('.csv')]
    for n in [*TABLES, *sorted(set(other)-set(TABLES))]:
        file = n+'.csv'
        data = src.read(RELEASE+file)
        rows = read_csv(data)
        headings = next(rows)
        cols = list(map(snake, headings))
        check(len(set(cols))==len(cols), 'Ambiguous headers in '+file)
        t, pk = TABLES.get(n, ('study_rows',''))
        c.execute('insert into datasets values(?,?,?,?,?,?)',
                  (file,t,0,compact(headings),compact(cols),digest(data)))
        if t!='study_rows':
            create_table(c,t,cols,pk.split())
            kinds = [col_type(t,k) for k in cols]
            def values():
                for i, row in enumerate(rows,1):
                    check(len(row)==len(headings), (file,i))
                    try:
                        yield tuple(coerce(x,k) for x,k in zip(row,kinds))
                    except ValueError as e:
                        raise ValueError((file,i,str(e))) from e
            q = 'insert into '+ident(t)+' values('+','.join('?' for x in cols)+')'
            count = c.executemany(q, values()).rowcount
        else:
            def values():
                for i, row in enumerate(rows,1):
                    check(len(row)==len(headings), (file,i))
                    yield file,i,compact(dict(zip(cols,row)))
            count = c.executemany('insert into study_rows values(?,?,?)',values()).rowcount
        c.execute('update datasets set rows=? where file=?',(count,file))
        if t=='cities':
            c.executemany('insert into candidate_keys values(?,?,?)',
                          ((k,city,int(k in ids)) for k,city in keys.items()))
        if n in TABLES:
            print(t, count, flush=True)



def load_links(c):
    c.executescript("""
    create table lead_links(
        lead_id text not null references search_leads(lead_id), position integer not null,
        recorded_id text not null, reported_outcome text,
        candidate_id text not null references candidate_keys(candidate_id),
        via_listing text references listings(source_id),
        primary key(lead_id,position)
    ) without rowid;
    create unique index area_by_city on area_notes(city,area_with_no_separate_rank);
    create table area_guides(
        city text not null, area text not null, guide_id text not null references guides(guide_id),
        primary key(city,area,guide_id),
        foreign key(city,area) references area_notes(city,area_with_no_separate_rank)
    ) without rowid;
    create index lead_candidates on lead_links(candidate_id);
    create index mention_articles on mentions(comparison_id,guide_id);
    create view listing_files as
    select l.source_id,l.candidate_id,l.listing_url,f.path,f.series,f.observed,f.sha256
    from listings l join discovery_files f on f.url=l.listing_url;
    """)
    keys = {x[0]for x in c.execute('select candidate_id from candidate_keys')}
    listing_to_key=dict(c.execute('select source_id,candidate_id from listings'))
    for lead,ids,outcomes in c.execute('select lead_id, record_links, related_decisions from search_leads'):
        ids, outcomes = split_links(ids), split_links(outcomes)
        check(len(ids)==len(outcomes),lead)
        for pos,(ref,reason) in enumerate(zip(ids,outcomes),1):
            via = None if ref in keys else ref
            key = ref if ref in keys else listing_to_key[ref]
            check(ref not in listing_to_key or key==listing_to_key[ref],ref)
            c.execute('insert into lead_links values(?,?,?,?,?,?)',(lead,pos,ref,reason,key,via))
    for city,name,ids in c.execute('select city,area_with_no_separate_rank,guide_ids from area_notes'):
        c.executemany('insert into area_guides values(?,?,?)',((city,name,g)for g in split_links(ids)))

def verify_links(c):
    check(one(c,'select count(*) from lead_links')==3232,'Search lead references')
    check(one(c,'select count(*) from lead_links where via_listing is not null')==4,'Listing aliases')
    check(one(c,'select count(*) from area_guides')==836,'Area references')
    check(one(c,'select count(*) from area_guides a join guides g using(guide_id) where g.city<>a.city')==0,'Area cities')
    check(one(c,'select count(*) from lead_links a join candidate_keys k using(candidate_id) join search_leads s using(lead_id) where k.city<>s.city')==0,'Lead cities')
    check(one(c,'select count(*) from lead_links a join listings l on a.via_listing=l.source_id where l.candidate_id<>a.candidate_id')==0,'Listing references')
    lookup=defaultdict(set)
    for key,g,m in c.execute('select comparison_id,guide_id,mention_id from mentions where comparison_id is not null'):
        lookup[key,g].add(m)
    for key,g,ids in c.execute('select comparison_id,guide_id,mention_ids from guide_links'):
        check(lookup.pop((key,g),set())==set(split_links(ids)),(key,g))
    check(not lookup,'Unresolved linked mentions')



def load_second_look(c, src):
    """Read the authored literals and published KML. Never execute the original scripts."""
    py = ast.parse(src.read('atlas3/analysis_shanghai/visits.py'))
    visits = [tuple(ast.literal_eval(arg) for arg in node.value.args)
              for node in py.body if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call)
              and isinstance(node.value.func,ast.Name) and node.value.func.id=='add']
    links = json.loads(src.read('atlas3/analysis_shanghai/links.json'))
    pins = ET.fromstring(src.read(OUTPUT+'Shanghai-second-look.kml')).findall('.//{*}Placemark')
    check(len(visits)==len(pins)==13, 'Shanghai supplement mismatch')
    for i,(visit,pin) in enumerate(zip(visits,pins),1):
        name_id, title, local, location, why, note, refs = visit
        check(title in pin.findtext('{*}name'), 'Incorrect supplemental pin')
        lng,lat = map(float,pin.findtext('.//{*}coordinates').split(',')[:2])
        key = 'sh-'+name_id if name_id!='walk' else None
        category = ('Areas' if key is None else
                    c.execute('select category from candidates where candidate_id=?',(key,)).fetchone()[0])
        c.execute("insert into second_look values(?,?,?,?,?,?,?,?,?,?,?)",
                  (i,'Shanghai',key,title,local,location,category,why,note,lat,lng))
        for j,(label,slug) in enumerate(refs,1):
            guide = 'sh-'+slug if slug.startswith('G') else None
            url = (c.execute('select url from guides where guide_id=?',(guide,)).fetchone()[0]
                   if guide else slug if slug.startswith('https') else links[slug])
            c.execute('insert into second_look_sources values(?,?,?,?,?)',(i,j,label,url,guide))

def unpack(encoding, data):
    if encoding == 'utf8':
        return data.encode('utf8')
    return zlib.decompress(data) if encoding == 'zlib' else data

class Documents:
    def __init__(self,c):
        self.c = c
        self.known = set()

    def put(self, b, *, inline=False):
        sha = digest(b)
        if sha in self.known:
            return sha
        codec, payload = 'binary', b
        if inline or len(b)<=3000:
            try:
                payload = b.decode('utf-8')
                codec='utf8'
            except UnicodeDecodeError:
                pass
        if codec=='binary':
            packed = zlib.compress(b,6)
            if len(packed)<len(b):
                codec,payload = 'zlib',packed
        self.c.execute('insert into documents values(?,?,?,?)',(sha,len(b),codec,payload))
        self.known.add(sha)
        return sha

def load_discovery(c,src,docs):
    checks = dict(reversed(line.split('  ',1)) for line in
                  src.read('discovery/SHA256SUMS.txt').decode().splitlines())
    for stem in PACKS:
        idx, archive = (src.read('discovery/'+stem+x) for x in ('.csv','.zip'))
        check(digest(idx)==checks[stem+'.csv'] and digest(archive)==checks[stem+'.zip'],
              'Broken source archive '+stem)
        catalog = list(csv.DictReader(io.StringIO(idx.decode('utf-8-sig'),newline='')))
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            check(len(set(z.namelist()))==len(z.namelist()),'Duplicate ZIP member')
            check({r['ZIP member'] for r in catalog} == set(z.namelist()),stem)
            indexed = {}
            for member in z.namelist():
                raw = z.read(member)
                # Preserve raw observations as SQL-readable text. Bigger working files
                # use lossless compression and can be retrieved with the extract command.
                as_text = stem=='observations' or len(raw)<=12288
                indexed[member] = (docs.put(raw,inline=as_text),len(raw))
            rows = []
            for r in catalog:
                member = r['ZIP member']
                sha, size = indexed[member]
                check(size==int(r['Bytes']) and sha==r['SHA256'],member)
                check(bool(r['Changes'])==(sha!=r['Original SHA256']),member)
                rows.append((r['Original path'],stem,r['Group'],member,r['Source URL']or None,
                             r['Observed']or None,r['Original SHA256'],r['Changes']or None,sha))
            c.executemany('insert into discovery_files values(?,?,?,?,?,?,?,?,?)',rows)
        print('Discovery',stem,len(catalog),flush=True)

# Large generated formats, third-party assets and transport archives stay in the
# preserved Git snapshot. The research inside each discovery package is above.
SKIP = {'.zip','.ttf','.pdf','.xlsx','.html','.bin','.roads','.labels','.png','.jpg','.css','.js','.mjs'}
def is_input(f):
    return PurePosixPath(f).suffix.lower() not in SKIP

def load_repository(c,src,docs):
    known = {}
    for path,(oid,size) in src.tree.items():
        embedded = is_input(path)
        if oid not in known or (embedded and known[oid]not in docs.known):
            raw = src.read(path)
            check(len(raw)==size,path)
            sha = docs.put(raw) if embedded else digest(raw)
            known[oid]=sha
            if path.startswith('archive/') and path.endswith('.zip'):
                with zipfile.ZipFile(io.BytesIO(raw))as z:
                    for name in z.namelist():
                        if not name.endswith('/') and is_input(name):
                            h=docs.put(z.read(name))
                            c.execute('insert into edition_files values(?,?,?)',(path,name,h))
        c.execute('insert into repository_files values (?,?,?,?,?)',(path,oid,size,known[oid],int(embedded)))
    print('Source tree',len(src.tree),'files indexed,',len(docs.known),'unique documents',flush=True)

VIEWS = """
create index candidates_by_city on candidates(city,category,outcome);
create index listings_for_candidate on listings(candidate_id,role);
create index places_by_category on places(category,city,city_rank);
create index mentions_by_guide on mentions(guide_id,candidate_id);
create index mentions_by_candidate on mentions(candidate_id,guide_id);
create index mentions_by_name on mentions(name_id);
create index links_by_guide on guide_links(guide_id,atlas_id);
create index links_by_visit on guide_links(atlas_id,revised_link);
create index choices_by_candidate on guide_assessments(candidate_id);
create index files_by_sha on discovery_files(sha256);
create index files_by_url on discovery_files(url) where url is not null;
create index files_by_type on discovery_files(series,topic);
create index listings_by_url on listings(listing_url);
create index articles_by_url on guides(url);

create view city_summary as
select s.city,
       (select count(*) from places p where p.city=s.city) as places,
       (select count(*) from candidates c where c.city=s.city) as decisions,
       (select count(*) from listings x where x.city=s.city) as listings,
       (select count(*) from guides g where g.city=s.city and layer='Guide') as guides,
       (select count(*) from places p where p.city=s.city and p.guide_matches>0) as places_with_guide,
       (select count(*) from places p where p.city=s.city and p.guide_matches=0) as places_without_guide,
       (select count(distinct outing) from outing_stops o where o.city=s.city) as outings
from cities s;

create view place_guides as
select g.atlas_id,g.place,g.city,g.guide_id,g.route,g.match_basis,
       s.title,s.url,s.publisher,s.publisher_family,s.language,g.family_vote
from guide_links g join guides s using (guide_id)
where g.revised_link='Yes' and g.atlas_id is not null;

create view place_listings as
select p.atlas_id,p.place,l.* from places p join listings l on l.candidate_id=p.atlas_id
where l.supports_selected_visit='Yes';

create view unassessed_listings as
select l.* from listings l join candidate_keys k using(candidate_id) where k.has_decision=0;

create view raw_observations as
select f.path,f.topic,f.url,f.observed,f.changes,f.sha256,d.content as payload
from discovery_files f join documents d on d.sha256=f.sha256
where f.series='observations';

create view observations_by_content as
select r.sha256,min(r.path) as example_path,count(*) as file_copies,
       d.content as payload
from discovery_files r join documents d on d.sha256=r.sha256
where r.series='observations' group by r.sha256;

create view guide_mentions as
select m.* from mentions m where layer='Guide';

create view outings as
select city,outing,title,plan,count(*) stops,max(total_straight_line_metres) as straight_line_metres
from outing_stops group by city,outing,title,plan;
"""

def build(src, c):
    c.execute('pragma page_size=4096')
    c.execute('pragma journal_mode=DELETE')
    c.execute('pragma synchronous=NORMAL')
    c.execute('pragma cache_size=-128000')
    c.execute('pragma foreign_keys=ON')
    c.execute('pragma user_version=1')
    c.executescript(BASE_SCHEMA)
    c.executemany('insert into metadata values(?,?)',[
        ('source_commit',REVISION),('edition','2026-12-28'),('schema','1'),
        ('purpose','Read-only snapshot of the nine-city travel atlas'),
        ('source','https://github.com/achrysaetos/city-attractions-v3/tree/'+REVISION),
        ('credits','See atlas3/delivery/City-Atlas/Credits.txt in repository_files'),
        ('map_data','© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright'),
        ('provenance','Changes in discovery_files describe redactions in the source release. Original means the research snapshot before that redaction.'),
    ])
    load_tables(c, src)
    load_second_look(c, src)
    docs = Documents(c)
    load_discovery(c,src,docs)
    load_repository(c,src,docs)
    load_links(c)
    c.executescript(VIEWS)
    c.execute('analyze')
    c.commit()


def one(c,sql,params=()):
    row = c.execute(sql,params).fetchone()
    check(row is not None, 'No result: '+sql)
    return row[0]

def document(c, path):
    row = c.execute("""
        select d.sha256,d.encoding,d.content from documents d
        join (
            select sha256 from discovery_files where path=?
            union all select sha256 from repository_files where path=? and embedded=1
        ) f on f.sha256=d.sha256 limit 1
        """,(path,path)).fetchone()
    check(row, 'No embedded document at '+path)
    sha,codec,data = row
    raw = unpack(codec,data)
    check(sha==digest(raw),path)
    return raw

def verify_csv(c):
    """Read the embedded originals and compare each imported field, without a CSV export."""
    total = 0
    for file,t,n,headings,columns,sha in c.execute('select * from datasets'):
        raw = document(c,RELEASE+file)
        check(digest(raw)==sha,file)
        rows = read_csv(raw)
        headers = next(rows)
        cols = list(map(snake,headers))
        check(headers==json.loads(headings) and cols==json.loads(columns),file)
        count = 0
        if t=='study_rows':
            actual = c.execute('select fields from study_rows where file=? order by row_number',(file,))
            for original in rows:
                value = actual.fetchone()
                check(value and json.loads(value[0])==dict(zip(cols,original)),(file,count))
                count+=1
        else:
            kinds = [col_type(t,k) for k in cols]
            actual = c.execute('select * from '+ident(t)+' order by rowid')
            for original in rows:
                expected=tuple(coerce(v,k) for v,k in zip(original,kinds))
                check(actual.fetchone()==expected,(file,count))
                count+=1
        check(count==n and actual.fetchone()is None,(file,n,count))
        total+=count
    check(total==220642 and one(c,'select count(*) from datasets')==60,total)
    print(f'All 60 published CSVs agree, including {total:,} rows across overlapping tables.',flush=True)

def verify_documents(c):
    hashes = {}
    for sha,size,codec,data in c.execute('select * from documents'):
        raw=unpack(codec,data)
        check(len(raw)==size and digest(raw)==sha,sha)
        hashes[sha]=size
    for path,sha,size in c.execute('select path,sha256,bytes from repository_files where embedded=1'):
        check(hashes[sha]==size,path)
    check(one(c,'select count(*) from repository_files')==4037,'Git manifest')
    seen = Counter()
    for stem in PACKS:
        original=document(c,'discovery/'+stem+'.csv')
        rows=csv.DictReader(io.StringIO(original.decode('utf-8-sig'),newline=''))
        stored={r[0]:r[1:]for r in c.execute('select * from discovery_files where series=?',(stem,))}
        for d in rows:
            path = d['Original path']
            expected=(stem,d['Group'],d['ZIP member'],d['Source URL']or None,d['Observed']or None,
                      d['Original SHA256'],d['Changes']or None,d['SHA256'])
            check(stored.pop(path)==expected and hashes[d['SHA256']]==int(d['Bytes']),path)
            if stem=='observations' and path.endswith('.json'):
                seen[path.split('/')[0]]+=1
        check(not stored,'Unindexed rows in '+stem)
    check(seen=={'atlas3':4225,'atlas2':11153,'research':10101},seen)
    check(one(c,"select count(*) from raw_observations where typeof(payload)<>'text' or not json_valid(payload)")==0,
          'Raw observations must be readable JSON')
    check(one(c,"select count(*) from discovery_files where path glob 'atlas3/raw/*.json' and sha256<>source_sha256")==0,
          'Changed current research')
    print(f'All 37,613 discovery paths and {len(hashes):,} embedded contents verified.',flush=True)

def has_rankings(c):
    """The original review snapshot is embedded in the later trip edition."""
    return bool(one(c, "SELECT count(*) FROM sqlite_master WHERE name IN ('atlas_ranking','atlas_list')"))

def verify_additions(c, city_count):
    """Recompute admissions from individual observations and audit pair provenance."""
    # The newer archive extends the same tables and keeps all earlier checkpoints.
    counts = {
        'atlas_map_data':12, 'atlas_city_research':3, 'atlas_balance':60,
        'atlas_rules':240, 'atlas_addition_listings':25659, 'atlas_assessments':1952,
        'atlas_source_register':2250, 'atlas_nominations':10629, 'atlas_included_stops':272,
        'atlas_decision_trials':10836, 'atlas_checklist':43, 'atlas_district_coverage':430,
        'atlas_passage_credits':3134, 'atlas_checkpoints':5751,
    }
    checkpoints = {'': ('start', 'calibration', 'guides', 'first-ranking', 'probe')}
    europe_codes = set()
    if city_count == 19:
        counts.update(
            atlas_map_data=19, atlas_city_research=10, atlas_balance=95,
            atlas_rules=380, atlas_addition_listings=76604, atlas_assessments=5788,
            atlas_source_register=11301, atlas_nominations=51122, atlas_included_stops=756,
            atlas_decision_trials=32208, atlas_checklist=479, atlas_district_coverage=985,
            atlas_passage_credits=9156, atlas_checkpoints=16586,
        )
        europe_codes = {'pa', 'rm', 'lo', 'bc', 'am', 'cp', 'zh'}
        checkpoints['europe/'] = ('00-scope', '01-public', '02-guides', 'first-ranking', 'pre-reserve', 'reserve')
    for table, n in counts.items():
        check(one(c,'SELECT count(*) FROM '+ident(table)) == n, table)
    archived = {}
    manifests = {}
    for path, source, edits, sha, size, data in c.execute(
            'SELECT path,source_sha256,redactions,sha256,original_bytes,contents FROM atlas_research_files'):
        raw = gzip.decompress(data)
        check(len(raw) == size and digest(raw) == sha, path)
        check((edits > 0) == (source != sha), path)
        archived[path] = source
        if path.endswith('.sha256'):
            manifests[path] = raw.decode('utf-8').splitlines()
    for prefix, names in checkpoints.items():
        for checkpoint in names:
            name = f'{prefix}checks/{checkpoint}.sha256'
            check(manifests.get(name), name)
            for record in manifests[name]:
                original, path = record.split('  ', 1)
                check(archived.get(prefix + path) == original, prefix + path)
    for code, stage, sha in c.execute("""
        SELECT DISTINCT substr(case_id,1,2), stage, stage_digest FROM atlas_checkpoints
    """):
        folder = {'First cut':'checks/first', 'Before reserved test':'checks/probe', 'Final':'build'}[stage]
        prefix = 'europe/' if code in europe_codes else ''
        check(archived[f'{prefix}{folder}/{code}.json'] == sha, stage)
    for city, sha, data in c.execute('SELECT city,sha256,map_and_context FROM atlas_map_data'):
        check(digest(gzip.decompress(data)) == sha, city)

    rules = defaultdict(list)
    for city, cat, path, _, *limits in c.execute('SELECT * FROM atlas_addition_rules'):
        rules[city,cat].append((path, *limits))
    check(len(rules) == counts['atlas_city_research'] * 5 and all(len(r) == 4 for r in rules.values()), 'Admission tests')
    samples = defaultdict(list)
    for key, platform, stars, n, uid in c.execute("""
        SELECT r.case_id,l.platform_code,l.stars,l.count,o.external_id
        FROM atlas_case_ratings r JOIN atlas_addition_listings l USING(source_id)
        JOIN atlas_observations o USING(source_id) WHERE r.counted
    """):
        check(0 < stars <= 5 and n > 0, key)
        samples[key].append((n, stars, platform, uid))
    for key, city, cat, passed, veto, n, stars, combined in c.execute("""
        SELECT case_id,city,category,public_pass,public_triggers_veto,lead_count,lead_stars,combined
        FROM atlas_assessments JOIN atlas_decisions USING(case_id)
    """):
        obs = samples[key]
        if not obs:
            check(not passed and not veto and n is stars is combined is None, key)
            continue
        check(len(obs) == len({row[2] for row in obs}), key)
        top = min(obs, key=lambda row: (-row[0], row[3]))
        q = sum(math.sqrt(k)*r for k,r,_,_ in obs) / sum(math.sqrt(k) for k,_,_,_ in obs)
        check((n,stars) == top[:2] and math.isclose(combined,q,abs_tol=1e-9),key)
        low = any(k >= 100 and (r < 3.5 or (r < 3.9 and 4*k >= n)) for k,r,_,_ in obs)
        qualified = any(
            n >= size and stars >= lead and q+1e-9 >= minimum and
            (name != 'Agreement' or sum(k >= cutoff and r >= both for k,r,_,_ in obs) >= 2)
            for name,size,lead,minimum,both,cutoff,_ in rules[city,cat]
        )
        check(low == veto and passed == (qualified and not low), key)
    # A repeated reference can include both a factual note and an endorsement.
    # Match the qualifying passage on each side, independent of display order.
    check(one(c,"""
        SELECT count(*) FROM atlas_pairs p JOIN atlas_assessments s USING(case_id)
        JOIN atlas_decisions d USING(case_id) WHERE NOT EXISTS (
            SELECT 1 FROM atlas_citations a JOIN atlas_citations b USING(case_id)
            JOIN atlas_passage_credits ca ON a.case_id=ca.case_id AND a.position=ca.position
            JOIN atlas_passage_credits cb ON b.case_id=cb.case_id AND b.position=cb.position
            WHERE a.case_id=p.case_id AND a.source_key=p.source_a AND b.source_key=p.source_b
            AND a.in_valid_pair=1 AND b.in_valid_pair=1 AND a.origin_family<>b.origin_family
            AND NOT EXISTS (SELECT value FROM json_each(ca.author_keys)
                            INTERSECT SELECT value FROM json_each(cb.author_keys))
            AND a.grade IN ('A','B') AND b.grade IN ('A','B') AND (a.grade='A' OR b.grade='A')
            AND (substr(a.vintage,1,4) BETWEEN '2024' AND '2026'
              OR substr(b.vintage,1,4) BETWEEN '2024' AND '2026'
              OR (d.category IN ('Areas','Sights') AND length(d.continuity)>0)))
    """) == 0, 'Invalid credited source pair')
    check(one(c,"""
        SELECT count(*) FROM atlas_assessments s JOIN atlas_list a ON a.visit_id=s.case_id
        WHERE s.public_triggers_veto OR s.public_pass<>a.review_route OR s.admission<>a.admission
        OR s.raw_pair_pass<>a.editorial_route OR s.lead_count IS NOT a.lead_count
        OR s.combined IS NOT a.combined_stars OR a.pin_source='' OR a.local_name=''
    """) == 0, 'New visit evidence')
    check(one(c,"""
        SELECT count(*) FROM atlas_assessments s JOIN atlas_decisions d USING(case_id)
        LEFT JOIN (SELECT case_id,count(*) n FROM atlas_pairs GROUP BY case_id) p USING(case_id)
        WHERE s.raw_pair_pass IS NOT (p.n IS NOT NULL) OR s.selected IS NOT d.selected
           OR d.independent_route IS NOT (s.raw_pair_pass AND NOT s.public_triggers_veto)
           OR s.admission IS NOT CASE WHEN s.public_pass AND d.independent_route THEN 'Both'
             WHEN s.public_pass THEN 'Reviews' WHEN d.independent_route THEN 'Editorial' ELSE '' END
    """) == 0, 'Assessment routes')
    check(one(c,"""
        SELECT count(*) FROM atlas_source_register r JOIN atlas_sources g USING(source_key)
        WHERE length(raw_sha256) <> 64 OR (reserved_publisher AND study_stage <> 'hold')
           OR g.old_mentions <> (SELECT count(*) FROM atlas_nominations n WHERE n.source_key=r.source_key)
    """) == 0, 'Discovery records')
    check(one(c,"""
        SELECT count(*) FROM atlas_city_research e
        WHERE e.public_records <> (SELECT count(*) FROM atlas_addition_listings WHERE city=e.city)
           OR e.evaluated_cases <> (SELECT count(*) FROM atlas_decisions WHERE city=e.city)
           OR e.registered_documents <> (SELECT count(*) FROM atlas_sources WHERE city=e.city)
           OR e.nominations <> (SELECT count(*) FROM atlas_nominations WHERE city=e.city)
           OR e.districts <> (SELECT count(*) FROM atlas_scope WHERE city=e.city)
    """) == 0, 'City research totals')
    print(f"Verified {counts['atlas_city_research']} research registers, ratings, exclusions and credited pairs.",flush=True)

def verify_rankings(c):
    expanded = one(c, "SELECT count(*) FROM sqlite_master WHERE name='atlas_city_research'")
    totals = dict(c.execute("SELECT city, count(*) FROM atlas_list GROUP BY city"))
    expected = {'Beijing':131, 'Hong Kong':176, 'Kyoto':166, 'Osaka':126, 'Shanghai':183,
                'Shenzhen':90, 'Singapore':203, 'Taipei':168, 'Tokyo':220}
    if expanded:
        expected.update(Bangkok=160, Seoul=161, Guangzhou=85)
        if one(c, "SELECT count(*) FROM atlas_city_research WHERE code='pa'"):
            expected.update(Paris=198, Rome=158, London=251, Barcelona=138,
                            Amsterdam=151, Copenhagen=132, Zurich=85)
    city_count = len(expected)
    # Review rows, pairs, included stops, two weeks, four weeks, Essentials.
    reviews, pairs, stops, two, four, essentials = {
        9: (2820, 2276, 110, 721, 1266, 211),
        12: (3664, 3070, 382, 937, 1648, 287),
        19: (5830, 4870, 866, 1539, 2734, 501),
    }[city_count]
    places = sum(expected.values())
    check(totals == expected, 'Balanced city totals')
    check(dict(c.execute('SELECT city,visits FROM atlas_city_summary')) == totals, 'City summary')
    for sql, expected in [
        ("SELECT count(*) FROM atlas_visits",places),
        ("SELECT count(*) FROM atlas_ranking",places),
        ("SELECT count(DISTINCT visit_id) FROM atlas_list",places),
        ("SELECT count(*) FROM atlas_decisions WHERE selected=1",places),
        ("SELECT count(*) FROM atlas_reviews",reviews),
        ("SELECT count(*) FROM atlas_pairs",pairs),
        ("SELECT count(*) FROM atlas_inclusions",stops),
        ("SELECT count(*) FROM atlas_list WHERE two_week_pick=1",two),
        ("SELECT count(*) FROM atlas_list WHERE four_week_pick=1",four),
        ("SELECT count(*) FROM atlas_list WHERE desirability='Essential'",essentials),
        ("SELECT count(*) FROM atlas_list WHERE two_week_pick > four_week_pick "
         "OR (desirability='Essential' AND two_week_pick<>1) "
         "OR (desirability='Optional')<>(four_week_pick=0) "
         "OR latitude IS NULL OR longitude IS NULL OR length(trim(priority_reason))=0",0),
        ("SELECT count(*) FROM (SELECT city_rank, category_rank, "
         "row_number() OVER (PARTITION BY city ORDER BY city_rank) city_pos, "
         "row_number() OVER (PARTITION BY city,category ORDER BY city_rank) category_pos "
         "FROM atlas_list) WHERE city_rank IS NOT city_pos OR category_rank IS NOT category_pos",0),
        ("SELECT count(*) FROM atlas_list a LEFT JOIN atlas_decisions d ON d.case_id=a.visit_id "
         "WHERE d.selected IS NOT 1 OR a.category IS NOT d.category OR a.city IS NOT d.city "
         "OR a.editorial_route IS NOT d.independent_route "
         "OR a.admission IS NOT CASE WHEN a.review_route AND a.editorial_route THEN 'Both' "
         "WHEN a.review_route THEN 'Reviews' WHEN a.editorial_route THEN 'Editorial' END",0),
        ("SELECT count(*) FROM atlas_list a LEFT JOIN "
         "(SELECT visit_id, count(*) n, count(DISTINCT platform_code) platforms FROM atlas_reviews GROUP BY visit_id) r "
         "USING(visit_id) WHERE a.rating_platforms IS NOT coalesce(r.n,0) OR r.n<>r.platforms "
         "OR (a.review_route AND r.n IS NULL)",0),
        ("SELECT count(*) FROM atlas_list a LEFT JOIN "
         "(SELECT case_id, count(*) n FROM atlas_pairs GROUP BY case_id) p ON p.case_id=a.visit_id "
         "WHERE a.independent_pairs IS NOT coalesce(p.n,0) OR a.editorial_route IS NOT (p.n IS NOT NULL)",0),
    ]:
        check(one(c,sql)==expected,sql)
    routes = {
        9: {'Both':674, 'Reviews':336, 'Editorial':453},
        12: {'Both':840, 'Reviews':462, 'Editorial':567},
        19: {'Both':1398, 'Reviews':705, 'Editorial':879},
    }[city_count]
    check(dict(c.execute('SELECT admission,count(*) FROM atlas_list GROUP BY admission')) == routes, 'Evidence routes')
    if expanded:
        verify_additions(c, city_count)
    print(f'Balanced edition verified. {places:,} ranked visits across {len(totals)} cities.',flush=True)

def verify(c):
    check(one(c,'pragma integrity_check')=='ok','SQLite integrity')
    check(not c.execute('pragma foreign_key_check').fetchone(),'Broken foreign key')
    check(one(c,"select value from metadata where key='source_commit'")==REVISION,'Wrong edition')
    if has_rankings(c):
        verify_rankings(c)
        print('Checking the preserved public review study and discovery archive.',flush=True)
    expected = {'cities':9,'places':1679,'candidates':37925,'candidate_keys':48125,
                'listings':54166,'place_listings':3590,'unassessed_listings':10213,
                'guides':3376,'mentions':36484,'guide_mentions':31782,'guide_links':10273,
                'place_guides':6378,'guide_assessments':2814,'name_groups':30635,
                'search_leads':4010,'outings':252,'outing_stops':794,'area_notes':175,
                'second_look':13,'discovery_files':37613,'raw_observations':25523}
    for table,n in expected.items():
        actual=one(c,'select count(*) from '+ident(table))
        check(actual==n,(table,actual,n))
    check(dict(c.execute('select city,places from city_summary'))==CITY_TOTALS,'Incorrect city totals')
    check(set(x[0]for x in c.execute('select distinct category from places'))==ALLOWED,'Categories')
    for sql,n in [
        ("select count(*) from candidates where outcome='Selected'",1679),
        ("select count(*) from places where priority='Signature visit'",435),
        ("select count(*) from places where guide_matches>0",1218),
        ("select count(*) from guides where layer='Guide'",2661),
        ("select count(*) from guides where layer='Reference'",715),
        ("select count(*) from discovery_files where changes is not null",2794),
        ("select count(*) from raw_observations where path like '%.json'",25479),
        ("select count(distinct sha256) from raw_observations where path like '%.json'",15386),
        ("select count(*) from second_look join places on candidate_id=atlas_id",0),
        ("select count(*) from unassessed_listings where role not in ('Outside','Closure flag')",0),
        ("select count(*) from candidates c join places p on c.candidate_id=p.atlas_id "
         "where c.outcome<>'Selected' or c.published_rank is not p.city_rank or c.place is not p.place "
         "or c.city<>p.city or c.category<>p.category",0),
        ("select count(*) from (select city from places group by city having min(city_rank)<>1 or max(city_rank)<>count(*))",0),
        ("select count(*) from listings l join candidate_keys k using(candidate_id) where k.city<>l.city",0),
        ("select count(*) from candidate_keys k left join candidates c using(candidate_id) "
         "where k.has_decision<>(c.candidate_id is not null)",0),
        ("select count(*) from guides g where g.mentions<>(select count(*) from mentions m where m.guide_id=g.guide_id)",0),
        ("select count(*) from mentions m join guides g using(guide_id) where m.layer<>g.layer or m.city<>g.city",0),
        ("select count(*) from guides g join guide_links x using(guide_id) where g.city<>x.city",0),
        ("select count(*) from places where lead_stars is null or lead_count is null or latitude is null or longitude is null",0),
    ]:
        check(one(c,sql)==n,sql)
    sources=defaultdict(set)
    for k,s in c.execute("select candidate_id,source_id from listings where role='Used'"):
        sources[k].add(s)
    for k,ids in c.execute('select candidate_id,source_ids from candidates'):
        check(set(split_links(ids))==sources[k],k)
    coverage=defaultdict(set)
    for k,g in c.execute('select atlas_id,guide_id from place_guides'):
        coverage[k].add(g)
    for k,ids,n in c.execute('select atlas_id,guide_ids,guide_matches from places'):
        check(set(split_links(ids))==coverage[k] and len(coverage[k])==n,k)
    print('Ranks, listings, article links, city counts and foreign keys agree.',flush=True)
    verify_links(c)
    verify_csv(c)
    verify_documents(c)


def readonly(path):
    c=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
    c.execute('pragma query_only=on')
    c.execute('pragma trusted_schema=off')
    return c

def write_new(db, repo):
    check(not db.exists(),'Choose a new output file')
    db.parent.mkdir(exist_ok=True,parents=True)
    # Publish only a completed, verified database. Temporary files share its volume.
    with tempfile.TemporaryDirectory(dir=db.parent) as root:
        work=Path(root)/'candidate.sqlite'
        c=sqlite3.connect(work)
        try:
            with Snapshot(repo)as src:
                build(src,c)
        finally:
            c.close()
        c=readonly(work)
        try:
            verify(c)
        finally:
            c.close()
        os.link(work,db)
    print('Created',db)

def extract(c,source,target):
    """Extract an exact CSV or archived file to a new path, never over an existing file."""
    if source.startswith('research::') and one(c, "SELECT count(*) FROM sqlite_master WHERE name='atlas_research_files'"):
        name = source.split('::', 1)[1]
        row = c.execute('SELECT sha256, contents FROM atlas_research_files WHERE path=?',(name,)).fetchone()
        check(row,'Missing research file')
        raw = gzip.decompress(row[1])
        check(digest(raw) == row[0],name)
    elif '::' in source:
        edition,name=source.split('::',1)
        row=c.execute('select d.sha256,d.encoding,d.content from edition_files f join documents d using(sha256) where f.edition=? and f.path=?',(edition,name)).fetchone()
        check(row,'Missing edition file')
        raw=unpack(*row[1:])
        check(digest(raw)==row[0],source)
    else:
        raw=document(c,source)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as f:
        f.write(raw)
    print('Restored',source,'to',target)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='op',required=True)
    for name,help_text in [('build','rebuild the December 28 review snapshot from the archived commit'),
                           ('verify','run the integrity and data checks'),
                           ('extract','restore one original by indexed path'),
                           ('summary','report counts per city')]:
        s=sub.add_parser(name,help=help_text)
        s.add_argument('database',type=Path)
        if name=='build':
            s.add_argument('--repo',type=Path,default=Path(__file__).resolve().parent,
                           help='Git repository containing the research commit')
        if name=='extract':
            s.add_argument('source',help='source path, or edition::member for old releases')
            s.add_argument('output',type=Path,help='new file')
    args=p.parse_args()
    if args.op=='build':
        write_new(args.database,args.repo)
        return
    c=readonly(args.database)
    try:
        if args.op=='verify':
            verify(c)
        elif args.op=='extract':
            extract(c,args.source,args.output)
        elif args.op=='summary':
            data=c.execute('SELECT * FROM atlas_city_summary ORDER BY city' if has_rankings(c)
                           else 'SELECT * FROM city_summary ORDER BY city')
            out=csv.writer(sys.stdout)
            out.writerow([d[0] for d in data.description])
            out.writerows(data)
    finally:
        c.close()

if __name__=='__main__':
    main()
