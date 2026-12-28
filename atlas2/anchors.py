from rank import *
def putpins(c,pairs):
 poi={r[0]:r for r in load('geo/'+c+'-poi.json')}
 old={l.split('|')[0]:l for l in manual(c,'pin')}
 for k,oid,*msg in pairs:
  a=poi[oid]
  url='https://www.openstreetmap.org/'+('node' if oid.startswith('n') else 'way')+'/'+oid[1:]
  old[k]='|'.join([k,str(a[1]),str(a[2]),url]+msg)
 Path('edits/'+c+'.pin').write_text('\n'.join(old.values())+'\n')
def listpins(c,s):
 putpins(c,[l.split(' ',2) for l in s.strip().splitlines() if l])
if __name__=='__main__':
 listpins('sz','''
c97782 w440551685
c10539168 w693802019
c83277 w1244784097
c83287 w215912569
c10539160 w508876179
c18167049 w269895570
c83260 n12449937169
c10795239 w1436820025
c18137387 w533923392
c18126848 n10779289608
c83232 n1554828611 Summit marker. Confirm the trailhead independently.
c83241 w248980045
c76829 n9128547122 Hilltop inside the park.
c18185955 w230847105 North building.
''')
 listpins('bj','''
c90824 w33658131
c90929 w235243285
c10523751 n4471021689
c31671994 w26514845
c76601 n269693885
c76657 w836663651
c88203 w30834653
c76672 w1351695740
c10521088 w638473398
c24358817 n14188682420
c76628 w1568246772
''')
