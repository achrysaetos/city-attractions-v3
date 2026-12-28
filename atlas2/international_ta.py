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
f=Fetch(4.2)
for zone in ['ty','ky','os','hk','sg','tw']:
 for mode in 'sr':ta_collect(zone,mode,1,f)
for zone in ['hk','os','ky','ty','sg','tw']:
 ta_collect(zone,'s',16 if zone not in ['tw','ty'] else 26,f)
 if zone!='tw':ta_collect(zone,'r',20 if zone!='ty' else 26,f)
