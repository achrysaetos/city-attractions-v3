"""Add fixed native XLSX hyperlinks and the printable itinerary range absent from the JS facade."""
from lxml import etree as ET
from zipfile import ZipFile,ZIP_DEFLATED
from urllib.parse import quote,urlsplit
from pathlib import Path
import sys,json,os,re
from subprocess import run
H='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
P='http://schemas.openxmlformats.org/package/2006/relationships'
w=Path('draft.xlsx')
target=Path(__file__).resolve().parents[2]/'outputs/five-category-atlas/City-Atlas.xlsx' if 'full' in sys.argv else Path('test.xlsx')
sections=json.load(open('details.json'))
params=[];checked=[]
with ZipFile(w) as f:parts={k:f.read(k) for k in f.namelist()}
def xml(a):return ET.tostring(a,encoding='UTF-8',xml_declaration=True,standalone=True)
book=ET.fromstring(parts['xl/workbook.xml'])
dn=book.find(H+'definedNames')
if dn is None:dn=ET.SubElement(book,H+'definedNames')
def clean(u):
 if u.startswith('#'):return u
 assert urlsplit(u).scheme in ('http','https')
 return quote(u,safe=':/.?&%#@-_~()[]+,;!=*$')
for name,o in sections.items():
 i=o['num'];file=f'xl/worksheets/sheet{i}.xml';rels=f'xl/worksheets/_rels/sheet{i}.xml.rels'
 sh=ET.fromstring(parts[file])
 view=sh.find(H+'sheetViews/'+H+'sheetView')
 if o['freeze']:
  pane=view.find(H+'pane')
  assert pane.get("topLeftCell")=="D6" and pane.get('xSplit')=='3' and pane.get('ySplit')=='5'
 # Printed pages show the information a traveller needs on the move.
 r=ET.SubElement(dn,H+'definedName',name='_xlnm.Print_Area',localSheetId=str(i-1))
 r.text=f"'{name}'!$B$1:"+f"$"+(o['print']or o['last'])+'$'+str(o['limit'])
 if o['freeze']:
  repeat=ET.SubElement(dn,H+'definedName',name='_xlnm.Print_Titles',localSheetId=str(i-1))
  repeat.text=f"'{name}'!$1:$5"
 position=next((z for z,n in enumerate(sh) if ET.QName(n).localname in ['pageMargins','drawing','tableParts','printOptions','pageSetup','rowBreaks','colBreaks','headerFooter','extLst']),len(sh))
 if sh.find(H+'pageSetup') is None:
  margins=sh.find(H+'pageMargins')
  sh.insert(sh.index(margins)+1 if margins is not None else position,ET.Element(H+'pageSetup',paperSize=('8' if o['print'] else '9')))
 rel=ET.fromstring(parts[rels]) if rels in parts else ET.Element('{'+P+'}Relationships',nsmap={None:P})
 links=ET.Element(H+'hyperlinks',nsmap={'r':R})
 sh.insert(position,links)
 for j,(cell,u) in enumerate(o['hyper']):
  if u.startswith('#'):
   ET.SubElement(links,H+'hyperlink',ref=cell,location=u[1:])
  else:
   key='rIdAtlas'+str(j+1)
   ET.SubElement(links,H+'hyperlink',attrib={'{'+R+'}id':key},ref=cell)
   ET.SubElement(rel,'{'+P+'}Relationship',Id=key,Type=R+'/hyperlink',Target=clean(u),TargetMode='External')
 if len(rel):parts[rels]=xml(rel)
 parts[file]=xml(sh)
 params+=['--print-output',name]
 checked+=['--title',f"{name}!B2:{o['last']}2",'--gutter',f"{name}!A"]
 for val in o['header']:checked+=['--neutral-header',name+'!'+val]
parts['xl/workbook.xml']=xml(book)
with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=7) as f:
 for k,d in parts.items():f.writestr(k,d)
print('Added',sum(len(z['hyper']) for z in sections.values()),'links',flush=True)
def tool(k,args=[]):
 p=run([sys.executable,'container_tools/'+k+'.py',str(target),*args])
 return p.returncode
assert tool('set_default_font',['--middle',*params])==0
issues=[tool('check_worksheet_order'),tool('check_style',['--middle',*params,*checked,'--authored-prose','Guide!B33:D42','--authored-prose','Comparison!B19:C32','--authored-prose','Rules!B29:C41','--authored-prose','Evidence!B19:C37','--decision-range','Guide!B19:C29']),tool('check_formulas',['--business-rule','Guide!C21','A blank weight means use the published 45, while zero is a valid rating-focused scenario.','--business-rule','Guide!D21','The warning distinguishes a missing weight from an intentional zero setting.','--subtotal','Guide!C15:I15','--subtotal','Evidence!C15','--subtotal','Evidence!E15:P15','--subtotal','Comparison!C15:F15','--subtotal','Comparison!H15:N15','--direct-link','Comparison!C6:C14','--direct-link','Guide!C42','--direct-link','Evidence!C6:C14','--direct-link','Evidence!E6:E14',*[x for name,o in sections.items() if o.get('checks')for x in ['--direct-link',f'{name}!Z6:AB{int(o["limit"])}']]])]
with ZipFile(target) as f:
 assert f.testzip()==None
 for name,o in sections.items():
  i=o['num'];rel=f'xl/worksheets/_rels/sheet{i}.xml.rels'
  sh=ET.fromstring(f.read(f'xl/worksheets/sheet{i}.xml'))
  link={x.get('Id'):x.get('Target') for x in ET.fromstring(f.read(rel))} if rel in f.namelist() else {}
  urls={a.get('ref'):link[a.get('{'+R+'}id')] if a.get('{'+R+'}id') else '#'+a.get('location') for a in sh.find(H+'hyperlinks')}
  assert urls=={c:clean(u)for c,u in o['hyper']},name
  assert len(urls)==len(o['hyper'])
  assert all(not c.get('t')=='e' for c in sh.iter(H+'c')),name
  if o.get('checks'):
   allcells={x.get('r'):x for x in sh.iter(H+'c')}
   for j,sc in enumerate(o['checks']['scores']):
    cell=allcells['Q'+str(j+6)];v=cell.find(H+'v').text
    assert abs(float(v)-sc)<0.000001,(name,j,sc,v)
print(target,target.stat().st_size,'validation',issues)
if any(issues):sys.exit(1)
