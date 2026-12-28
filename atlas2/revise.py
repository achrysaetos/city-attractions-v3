from finish import *
def note(c,ed):
 rows=Path('edits/'+c+'.guide').read_text().splitlines()
 seen=set()
 for i,l in enumerate(rows):
  pieces=l.split('|')
  if pieces[0] in ed:
   seen.add(pieces[0])
   nxt=ed[pieces[0]]
   if isinstance(nxt,tuple):
    field,nxt=nxt
   else:field=3
   if len(pieces)<=field:pieces.extend(['']*(field+1-len(pieces)))
   pieces[field]=nxt;rows[i]='|'.join(pieces)
 assert seen==set(ed),set(ed)-seen
 Path('edits/'+c+'.guide').write_text('\n'.join(rows)+'\n')

