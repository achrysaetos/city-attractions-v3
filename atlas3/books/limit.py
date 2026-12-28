"""Integrate article-specific editorial judgments after comparing a guide mention with the visit."""
from combine import *
from collections import defaultdict
scope=defaultdict(dict)
for c,k,i,why in rows(ROOT/'independent/scope-review.tsv'):
 i=guidekey(i)
 assert why and (k,i)not in scope[c]
 scope[c][(k,i)]=why
for c,kgs in scope.items():
 path=(ROOT/'guides' if c=='sh'else BASE/c)/'match'/'scope.tsv'
 path.write_text(''.join(k+'\t'+g+'\t'+why+'\n'for (k,g),why in sorted(kgs.items())))
 print(c,len(kgs))
