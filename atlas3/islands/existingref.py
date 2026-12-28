from intelligence import *
d=docmap(sys.argv[1])
for k in sys.argv[2:]:
 if k in d: print(k)
