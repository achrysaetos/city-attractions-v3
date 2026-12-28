from rv import *
which=sys.argv[2] if len(sys.argv)>2 else 'F'
arr=[x for x in a.arr if x['g'] in which and x['band'] and x['key'] not in p]
print(' | '.join(f"{idx} {x['name'][:42]}" for idx,x in enumerate(arr)))
pathlib.Path(z+'.'+which+'.other.tsv').write_text(''.join(f"{idx}\t{x['key']}\t{x['name']}\t{proof(x)}\t{x['state']}\n" for idx,x in enumerate(arr)))
