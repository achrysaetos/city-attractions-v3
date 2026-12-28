"""Make small, static TrueType instances of the Atlas OFL variable fonts."""
from pathlib import Path
import json, logging, hashlib, unicodedata
from fontTools.ttLib import TTFont as Face
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools import subset
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from bookdata import *
logging.getLogger('fontTools').setLevel(logging.ERROR)
SANS='GuideText'
MED='GuideSubhead'
BOLD='GuideBold'
SER='GuideSerif'
DISP='GuideDisplay'
COVER='GuideCover'
def lang(c):
    return 'GuideLocal'+SCRIPT[c].upper()

def clean(s):
    s=unicodedata.normalize('NFC',s)
    return s.translate({0x2010:'-',0x2011:'-',0x2012:'-',0x2013:'-',0x2014:'-',0x2212:'-',0x00ad:'',0x200b:'',0x202f:' ',0x00a0:' ',0x200d:'',0xfeff:''})

def instance(alias,base,weight,opsz=None,chars=None):
    path=LEGACY/'fonts'/f'{base}.ttf'
    key=hashlib.sha256(str(('edition-1',alias,weight,opsz,chars,path.stat().st_mtime_ns)).encode()).hexdigest()[:12]
    cache=TEMP/f'{alias}.{key}.ttf'
    if not cache.exists():
        f=Face(path)
        if chars is not None:
            opts=subset.Options()
            opts.layout_features=[]
            opts.hinting=False
            sub=subset.Subsetter(options=opts)
            sub.populate(text=chars)
            sub.subset(f)
        axes={'wght':weight}
        if opsz: axes['opsz']=opsz
        instantiateVariableFont(f,axes,inplace=True,optimize=True)
        for n,name in [(1,alias),(2,'Regular'),(3,'City Atlas '+alias),(4,alias),(6,alias)]:
            f['name'].removeNames(n)
            f['name'].setName(name,n,3,1,1033)
        f.recalcTimestamp=False
        f.save(cache)
    fm.registerFont(TTFont(alias,str(cache)))
    return str(cache)

def ready():
    entries={}
    for a,w in [(SANS,430),(MED,600),(BOLD,735)]:
        entries[a]=instance(a,'dmsans',w,12)
    for a,w,z in [(SER,550,17),(DISP,540,35),(COVER,540,52)]:
        entries[a]=instance(a,'newsreader',w,z)
    for script in ('sc','jp','tc'):
        chars=''.join(NATIVE[c]+''.join(native_line(r) for r in ALL[c]) for c in CITIES if SCRIPT[c]==script)
        chars+= ''.join(''.join(ch for ch in note if ord(ch)>=0x2e80) for p in PLANS if SCRIPT[p.city]==script for _,_,note in p.stops)
        chars=clean(chars+'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,()&’!-·/')
        unique=''.join(sorted(set(chars)))
        alias='GuideLocal'+script.upper()
        entries[alias]=instance(alias,'notosans'+script,480,None,unique)
    return entries
if __name__=='__main__':print(ready())

