from pathlib import Path
import json,re,sys
from qc import loc
pois=json.loads(Path('../../common/geo/sh-poi.json').read_text())
cross=json.loads(Path('../../checks/sh.cross.json').read_text())
entry=json.loads(Path('../../checks/sh.entry.json').read_text())
def around(pt,d=220,rx='.',n=10,src='poi'):
 src={'poi':pois,'cross':cross,'entry':entry,'all':pois+cross+entry}[src]
 match=sorted((dist,x)for x in src if (dist:=loc(pt,x[1:3]))<=d and re.search(rx,' '.join(x[3:]),re.I))
 for dist,x in match[:n]:print(dist,x[0],x[1],x[2],x[3],x[4],x[5])
old=(31.218503,121.445756)
new=(31.224424,121.465853)
at=(31.222396,121.461585)
one=(31.23681,121.470238)
wing=(31.237025,121.47381)
if __name__=='__main__':exec(sys.argv[1])
