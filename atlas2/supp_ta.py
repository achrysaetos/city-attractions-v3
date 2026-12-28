from ta import *
TA.update({
'ty':('298184','Tokyo_Tokyo_Prefecture_Kanto'),
'ky':('298564','Kyoto_Kyoto_Prefecture_Kinki'),
'os':('298566','Osaka_Osaka_Prefecture_Kinki'),
'hk':('294217','Hong_Kong'),
'sg':('294265','Singapore'),
'tw':('293910','Taiwan'),
'tpe':('293913','Taipei'),
'tch':('297910','Taichung'),
'kh':('297908','Kaohsiung'),
'tnan':('293912','Tainan'),
'ntp':('1432365','New_Taipei')})
f=Fetch(5.6)
for c,m,lim in [('tw','s',23),('sg','r',22),('tpe','r',12),('tch','r',5),('kh','r',5),('tnan','r',5)]:
 ta_collect(c,m,lim,f)
