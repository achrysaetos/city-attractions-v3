"""Estimate lengths for full approaches and selected crosschecks. Local network used only for plausibility."""
import sys
sys.dont_write_bytecode=True
from read import *
import walk
points={
 'ty':[['w27200','w126881','w126874','w116939'],['w79432.start','w118725','w79432'],['n675449217','w118725','w79432'],['n676637945','w118725','w79432'],['d6575730',(35.678553,139.736081),'w962'],['w126940',(35.661054,139.777927),'w126916','w4999875']],
 'ky':[['n7886699754','w31860','w36862'],['w394941','w4809115'],['w787','c10559113','w116737'],['w19782','w28261','w114939','w6120054','w31912']],
 'tw':[['w126782','w225008903','w126782','w528030'],['w5659732.start','w5659732','w5659732.start','w82849'],['n3495094880','w126745.start','w126745'],['w116931',(25.032271,121.56995),'w79224'],['w79089',(25.05005,121.57236),(25.050862,121.572997),(25.05155,121.5769)],['w79346','w126720']],
 'sg':[['w75235.start','w117032465','w75235','n5018172528',(1.360379,103.808943),'w117032465','w75235.start'],['w19194.start','w142598054','w19194','w2287429',(1.311203,103.812467),'w452748462'],['g22601','w212736',(1.338178,103.727907),'w979134']],
 'os':[['w462629',(34.669058,135.501289),'d1577664']],
 'hk':[['w28064','d1262280'],['w38678.start','w38678'],['w5145506.start','w5145506'],['d1723514.start','d1723514'],['w36573.start','w36573'],['d7801524.start','d7801524'],['w1518906.start','w1518906'],['w1725900.start','w1725900'],['w1814194.start','w1814194']],
 'sz':[['c83246',(22.524376,113.989084),(22.5246,113.987292),'c10762987'],['c111985046','w1394083777','c10558635']],
}
def alt(c):
 p,_=loads(c)
 wanted={z for seq in points[c] for z in seq}
 coords={x[0]:{'lat':x[1],'lon':x[2],'name':x[3]} for x in json.loads((root/'common/geo'/f'{c}-poi.json').read_text()) if x[0] in wanted}
 d={};routes=[]
 for seq in points[c]:
  for k in seq:
   if isinstance(k,tuple):z={'lat':k[0],'lon':k[1],'name':str(k)}
   elif k.endswith('.start'):z={**p[k[:-6]]['start'],'name':'start'}
   elif k in p:z=p[k]
   else:z=coords[k]
   d[str(k)]={**z,'walks':[1]}
  routes.append(dict(title=d[str(seq[0])]['name'],length=0,ids=list(map(str,seq))))
 return d,routes
walk.loads=alt
sys.argv.append('-v')
for s,cs in {'sg':['sg'],'tw':['tw'],'kn':['ky','os'],'ka':['ty'],'sz':['hk','sz']}.items():
 if any(c in sys.argv for c in cs):walk.audit(s,[c for c in cs if c in sys.argv])
