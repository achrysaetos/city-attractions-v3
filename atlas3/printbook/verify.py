"""Offline preflight for Field-Guide.pdf.

Uses the real annotations and embedded text, plus the printed QR patterns as
rendered independently by Poppler and MuPDF. No URLs are contacted.
"""
from collections import Counter, defaultdict
from functools import cache
import hashlib
import itertools
import math
import re
import subprocess
import unicodedata
from urllib.parse import parse_qs, urlsplit
from fontTools.ttLib import TTFont
from PIL import Image
from pypdf import PdfReader
import fitz
from bookdata import *
from readqr import BarcodeReader

def normalize(t):
    return ''.join(unicodedata.normalize('NFKC',t).split())

def contained(small,big,pad=.03):
    return small[0]>=big[0]-pad and small[1]>=big[1]-pad and small[2]<=big[2]+pad and small[3]<=big[3]+pad

def same_box(a,b):
    return all(abs(float(x)-y)<.01 for x,y in zip(a,b))

def overlap(a,b,pad=.01):
    return max(a[0],b[0])+pad<min(a[2],b[2]) and max(a[1],b[1])+pad<min(a[3],b[3])

def run(*args):
    return subprocess.check_output(list(map(str,args)),encoding='utf8')

def digest_file(f):
    with f.open('rb') as stream:
        sha=hashlib.sha256()
        for data in iter(lambda:stream.read(1024*1024),b''):
            sha.update(data)
        return sha.hexdigest()

def source_snapshot():
    paths=[ROOT/'final'/f'{c}.json' for c in CITIES]
    paths.extend(ROOT/'staging'/f'{c}.walks.tsv' for c in CITIES)
    paths.extend(ROOT/'tiles'/f'{c}.{kind}' for c in CITIES for kind in ('bin','roads'))
    paths.extend(LEGACY/'geo'/f'{c}-stations.json' for c in CITIES)
    paths.append(LEGACY/'geo'/'bj-poi.json')
    paths.extend(LEGACY/'fonts'/f'{name}.ttf'for name in ('dmsans','newsreader','notosanssc','notosanstc','notosansjp'))
    paths.extend(sorted(DIR.glob('*.py')))
    paths.append(DIR/'reviewed-access.json')
    return {str(f.relative_to(ROOT.parent)):digest_file(f)for f in paths}

def records():
    for p in PLANS:
        for key,title,body in p.stops:
            r=ROWS[p.city][key]
            yield p.page,r,title or r['name'],body
    for pg,(_,_,extras) in enumerate(EXTRAS,21):
        for e in extras:
            yield pg,e.row,e.row['name'],e.note

def validate_navigation(r):
    pin=r.get('start') or r
    assert nav(r)==href(pin['map'])
    parts=urlsplit(nav(r))
    query=parse_qs(parts.query)
    if r['city'] in ('sh','sz','bj'):
        assert parts.hostname=='uri.amap.com' and parts.path=='/marker'
        assert query['coordinate']==['gaode']
        assert query['name']==[r['native']]
        lon,lat=map(float,query['position'][0].split(','))
        # GCJ-02 and WGS84 will differ. Exact URI equality was established above.
        assert abs(lat-pin['lat'])<.02 and abs(lon-pin['lon'])<.02
        return 'AMap'
    assert parts.hostname=='www.google.com' and parts.path=='/maps/search/'
    assert query['api']==['1']
    q=query['query'][0]
    if re.fullmatch(r'-?\d+\.\d+,-?\d+\.\d+',q):
        lat,lon=map(float,q.split(','))
        assert abs(lat-pin['lat'])<.000001 and abs(lon-pin['lon'])<.000001, r['uid']
        return 'Google coordinates'
    assert (r['native'] or r['name']) in q, (q,r['uid'])
    return 'Google place ID' if 'query_place_id' in query else 'Google name'

def preflight(doc,reader,m,result):
    assert len(doc)==len(reader.pages)==len(m['pages'])==24
    assert len(m['maps'])==18 and len(m['qrs'])==27
    assert m['digest']==digest(), 'Atlas data changed. Check any factual updates and rebuild.'
    assert not m['errors']
    assert m['count']==COUNT==74
    assert len({r['uid'] for _,r,_,_ in records()})==COUNT
    assert len(check_access())==14
    assert not doc.needs_pass and not doc.is_encrypted and not reader.is_encrypted
    assert all(abs(q.rect.width-148*72/25.4)<.01 and abs(q.rect.height-210*72/25.4)<.01 and q.rotation==0 for q in doc)
    assert doc.get_toc()==[[level+1,title,pg]for pg,title,level in m['outline']]
    info=run('pdfinfo',BOOK)
    fontdata=run('pdffonts',BOOK)
    (TEMP/'pdfinfo.txt').write_text(info)
    (TEMP/'pdffonts.txt').write_text(fontdata)
    assert all(re.search(r'^'+k+r':\s+'+v,info,re.M)for k,v in [
        ('Pages','24'),('JavaScript','no'),('Form','none'),('Encrypted','no')])
    found=set()
    for line in fontdata.splitlines()[2:]:
        if not line:continue
        bits=line.split()
        assert bits[-5:-2]==['yes','yes','yes'],line
        found.add(bits[0].split('+',1)[-1])
    assert found==set(m['fontFiles']), (found,m['fontFiles'])
    result.update(pages=len(doc),size='A5 portrait',bookmarks=len(doc.get_toc()),
                  embedded_subsets=sorted(found),reviewed_notices=len(check_access()),
                  stops=COUNT,city_categories={CITY[c]:dict(Counter(r['category']for r in ALL[c]))for c in CITIES})
    print(f'PDF       {len(doc)} A5 pages, {len(doc.get_toc())} bookmarks, {len(found)} embedded TrueType subsets with Unicode maps')
    print(f'Content   {COUNT} distinct stops, 5 categories in each city, {len(check_access())} reviewed notices')

def annotations(reader,m,result):
    w,h=m['page']
    pageids={p.indirect_reference.idnum:i for i,p in enumerate(reader.pages,1)}
    internal=external=0
    observed=defaultdict(list)
    for pg,obj in enumerate(reader.pages,1):
        refs=obj.get('/Annots',[])
        expected=[l for l in m['links'] if l[0]==pg]
        assert len(refs)==len(expected)
        rects=[]
        for ref,(_,label,target,x,y,bw,bh) in zip(refs,expected):
            a=ref.get_object()
            assert a['/Subtype']=='/Link'
            rect=list(map(float,a['/Rect']))
            assert same_box(rect,(x,h-y-bh,x+bw,h-y)) and contained(rect,(0,0,w,h)),(pg,label)
            assert not any(overlap(rect,r)for r in rects),(pg,label,'link overlaps another link')
            rects.append(rect)
            if a.get('/Dest'):
                d=a['/Dest']
                assert d[1]=='/Fit'
                got=pageids[d[0].idnum]
                assert got!=pg, ('self-link',pg,label)
                internal+=1
            else:
                action=a['/A']
                assert action['/S']=='/URI'
                got=str(action['/URI'])
                assert got==href(got) and got.isascii() and not re.search(r'%(?![a-fA-F0-9]{2})',got),got
                external+=1
            assert got==target,(pg,label,got,target)
            observed[(pg,label)].append(got)
    navtypes=Counter()
    sources=set()
    for pg,r,title,body in records():
        key=r['uid']
        navtypes[validate_navigation(r)]+=1
        assert observed[(pg,key+' map')]==[nav(r)]
        assert observed[(pg,key+' source')]==[source(r)]
        candidates={href(o['url'])for o in r['proof']}
        if r.get('site'):candidates.add(href(r['site']))
        assert source(r) in candidates
        sources.add(source(r))
        if pg<=20:assert observed[(pg,key+' pin')]==[nav(r)]
        if notice(r) and notice(r)!=source(r):
            assert observed[(pg,key+' notice')]==[notice(r)]
    for p in PLANS:
        assert observed[(2,p.name)]==[p.page]
        assert observed[(p.page,'Start '+p.rows[0]['uid'])]==[nav(p.rows[0])]
        if p.notice:assert observed[(p.page,'Notice '+p.notice)]==[notice(ROWS[p.city][p.notice])]
    for c,(pg,e)in EXTRA.items():
        assert observed[(1,CITY[c])]==[IDXM[c][0]]
        assert observed[(pg,'Start '+e.row['uid'])]==[nav(e.row)]
    result.update(annotations=internal+external,internal=internal,external=external,
                  map_targets=dict(navtypes),unique_source_targets=len(sources))
    print(f'Links     {internal} internal, {external} external. Every source, access notice and map agrees with the atlas.')

def marker_geometry(m,result):
    total=0
    for p,geo in zip(PLANS,m['maps']):
        assert geo['page']==p.page
        assert len(geo['features'])==len(p.stops)
        x0,y0,x1,y1=geo['frame']
        lat,lon=geo['center']
        px_per_degree=111195*geo['scale']
        labels=[]
        for r,(uid,x,y,dx,dy) in zip(p.rows,geo['features']):
            assert uid==r['uid']
            assert abs(x-(x0+x1)/2-(r['lon']-lon)*px_per_degree*math.cos(math.radians(lat)))<.001
            assert abs(y-(y0+y1)/2+(r['lat']-lat)*px_per_degree)<.001
            assert contained((x,y,x,y),geo['frame'])
            box=dx-8.5,dy-8.5,dx+8.5,dy+8.5
            assert contained(box,geo['frame'])
            assert not any(overlap(box,prev)for prev in labels)
            assert any(pg==p.page and cap==uid+' pin' and same_box((px+w/2,py+h/2),(dx,dy))
                       for pg,cap,url,px,py,w,h in m['links'])
            labels.append(box)
            total+=1
        for title,pos in geo['labels']:
            if title.startswith('(unlabelled)'):print('Optional map label omitted',p.page,title)
    assert total==COUNT-len(CITIES)
    result.update(maps=len(m['maps']),numbered_markers=total)
    print(f'Maps      {len(m["maps"])} locator maps, {total} projected points and numbered links in visit order')


def text_boxes(doc,m,result):
    """Compare strings from two readers. Use real outlines for ascenders and descenders."""
    w,h=m['page']
    allparts=run('pdftotext','-raw',BOOK,'-').split('\f')
    texts=[[normalize(p.get_text())for p in doc],[normalize(t)for t in allparts[:len(doc)]]]
    assert all(len(doc)==len(versions) for versions in texts)
    for pages in texts:
        assert all(q and '\ufffd' not in q and '\x00' not in q for q in pages)
        for pg,r,title,body in records():
            for text in (title,native_line(r),body,r['category'].upper()):
                assert normalize(text) in pages[pg-1],(pg,r['uid'],text)
        for p in PLANS:
            for text in (p.name,p.arrival,p.advice,CITY[p.city],NATIVE[p.city],f'Atlas outing {p.atlas_no:02d}'):
                assert normalize(text) in pages[p.page-1],(p.page,text)
    @cache
    def bounds(face,char):
        ft=fonts[face]
        name=ft.getBestCmap()[ord(char)]
        g=ft['glyf'][name]
        k=ft['head'].unitsPerEm
        assert g.numberOfContours!=0,(face,char)
        return g.yMax/k,g.yMin/k
    fonts={f:TTFont(path)for f,path in m['fontFiles'].items()}
    boxes=defaultdict(list)
    cjk=0
    unrotated=0
    for pg,section,text,face,z,x,t,width,rotation in m['marks']:
        if face.startswith('GuideLocal'):cjk+=1
        metrics=[bounds(face,char)for char in text if not char.isspace()]
        assert metrics
        if not rotation:
            unrotated+=1
            assert all(normalize(text) in pages[pg-1] for pages in texts), ('unreadable',pg,text)
            rect=x,t-z*max(v[0]for v in metrics),x+width,t-z*min(v[1]for v in metrics)
        else:
            # The map only rotates road names. Centre is where local x = 0.
            center=x+width/2
            theta=math.radians(rotation)
            corners=[(center+u*math.cos(theta)-v*math.sin(theta), t-u*math.sin(theta)-v*math.cos(theta))
                     for u in (-width/2,width/2) for v in (z*max(x[0]for x in metrics),z*min(x[1]for x in metrics))]
            xx,yy=zip(*corners)
            rect=(min(xx),min(yy),max(xx),max(yy))
        assert contained(rect,(10,8,w-10,h-8)), (pg,'edge margin',text,rect)
        if section=='map':
            frame=m['maps'][pg-3]['frame']
            assert contained(rect,frame),(pg,'map edge',text,rect,frame)
            continue
        assert not rotation
        for label,prior in boxes[pg]:
            assert not overlap(rect,prior,.07), (pg,text,label,rect,prior)
        boxes[pg].append((text,rect))
        for page,uri,bx,by,side,modules in m['qrs']:
            if page==pg:
                assert not overlap(rect,(bx,by,bx+side,by+side)),('QR area',pg,text)
    for ft in fonts.values():ft.close()
    result.update(nonrotated_runs=unrotated,verified_local_runs=cjk,
                  text_runs=len(m['marks']),body_text_intersections=0)
    print(f'Type      {len(m["marks"])} runs, {cjk} regional text runs. All notes, names and body copy round-trip in Poppler and MuPDF.')

def montage(pages,number):
    sheet=None
    for i,n in enumerate(pages):
        with Image.open(TEMP/f'proof-{n:02d}.png') as p:
            small=p.convert('RGB').resize((530,752),Image.Resampling.LANCZOS)
        if sheet is None:sheet=Image.new('RGB',(2*544+14,2*766+14),'#c4cbc7')
        sheet.paste(small,(14+(i%2)*544,14+(i//2)*766))
    sheet.save(TEMP/f'overview-{number:02d}.png')

def script_preview(doc,m):
    # Proof local names as printed in the metadata row. Cross-check readers on each script.
    rows=[(3,'sh-t14159368'),(6,'ty-w393953'),(8,'ky-w5844827'),(15,'tw-w4878032'),
          (16,'tw-w454355'),(18,'hk-w19175'),(19,'sg-w417126')]
    strip=Image.new('RGB',(720,50*len(rows)),'#f4f4f2')
    for i,(pg,uid) in enumerate(rows):
        text,face,sz,x,y,bw,rotation=next(z[2:]for z in m['marks'] if z[0]==pg and z[1]=='stop '+uid and z[3].startswith('GuideLocal'))
        area=fitz.Rect(x-2,y-8.3,x+132,y+3.2)
        px=doc[pg-1].get_pixmap(dpi=180,clip=area)
        mu=Image.frombytes('RGB',(px.width,px.height),px.samples)
        with Image.open(TEMP/f'proof-{pg:02d}.png') as p:
            pop=p.crop(tuple(round(f*2.5)for f in area))
        strip.paste(pop,(10,8+50*i))
        strip.paste(mu,(372,8+50*i))
    strip.save(TEMP/'scripts.png')

def render(doc,m,result):
    """Render full pages with Poppler, then independently decode cropped QR patterns."""
    expected=[(p.page,nav(p.rows[0]))for p in PLANS]
    expected.extend((pg,nav(e.row))for pg,(_,_,extras)in enumerate(EXTRAS,21)for e in extras)
    assert expected==[tuple(q[:2])for q in m['qrs']]
    dpi=180
    run('pdftoppm','-r',dpi,'-png',BOOK,TEMP/'proof')
    reader=BarcodeReader()
    try:
        for n in range(1,len(doc)+1):
            with Image.open(TEMP/f'proof-{n:02d}.png')as img:
                assert img.size==tuple(math.ceil(v*dpi/72)for v in m['page'])
                assert img.convert('L').getextrema()[0]<80
                for pg,url,x,t,side,modules in m['qrs']:
                    if pg!=n:continue
                    box=tuple(round(v*dpi/72)for v in (x-1,t-1,x+side+1,t+side+1))
                    codes=reader.decode(img.crop(box))
                    assert codes==[url],('Poppler QR',pg,modules,codes)
        resolutions=[144,180,200,240,300]
        for res in resolutions:
            for pg,url,x,t,side,modules in m['qrs']:
                pix=doc[pg-1].get_pixmap(dpi=res,clip=fitz.Rect(x-1,t-1,x+side+1,t+side+1),colorspace=fitz.csGRAY)
                codes=reader.decode(Image.frombytes('L',(pix.width,pix.height),pix.samples))
                assert codes==[url],('MuPDF QR',pg,res,modules,codes)
    finally:reader.close()
    for i in range(6):
        montage(range(i*4+1,i*4+5),i+1)
    script_preview(doc,m)
    result.update(rendered_pages=24,qr_codes=len(expected),qr_passes=len(expected)*(1+len(resolutions)),
                  poppler_dpi=dpi,mupdf_dpi=resolutions)
    print(f'Proof     24 complete Poppler renders, {len(expected)} codes, {result["qr_passes"]} successful reads at 144-300 dpi')
    print('Images    tmp/pdfs/proof-*.png, overview-*.png and scripts.png')

def verify():
    if not __debug__: raise SystemExit('Run python3 verify.py with assertions enabled.')
    m=json.loads((TEMP/'manifest.json').read_text(encoding='utf8'))
    result={'file':BOOK.name,'bytes':BOOK.stat().st_size,'sha256':digest_file(BOOK),
            'scope':'Offline PDF, render and atlas target comparison. No live HTTP checks.',
            'data_digest':digest(),'source_sha256':source_snapshot()}
    reader=PdfReader(BOOK,strict=True)
    with fitz.open(BOOK)as doc:
        preflight(doc,reader,m,result)
        annotations(reader,m,result)
        marker_geometry(m,result)
        text_boxes(doc,m,result)
        render(doc,m,result)
    assert digest_file(BOOK)==result['sha256']
    assert source_snapshot()==result['source_sha256'], 'An input file changed while checking this run. Rebuild and rerun.'
    (TEMP/'qa.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('Verified ',BOOK.name,result['bytes'],'bytes')
    print('SHA-256  ',result['sha256'])
if __name__=='__main__':verify()
