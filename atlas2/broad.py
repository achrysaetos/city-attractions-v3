from directory import *
f=Fetch(10.05)
for city,loc,n in [('hk','Hong Kong',18),('sg','Singapore',12),('tw','Taipei',6),('tw','New Taipei',5),('tw','Taichung',5),('tw','Tainan',3),('tw','Kaohsiung',4),('tw','Taoyuan',3)]:
 directory_list(city,loc,n,'r',f)
for city,loc,n in [('hk','Hong Kong',5),('os','Osaka',5),('ky','Kyoto',4),('sg','Singapore',3)]:
 directory_list(city,loc,n,'b',f)
