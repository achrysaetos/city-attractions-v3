"""Sensitivity check for mainland platform coordinates in native map offsets."""
from math import sin,cos,pi,radians,sqrt,hypot,atan2
def bdgcj(lat,lon):
 x=lon-0.0065;y=lat-0.006
 z=sqrt(x*x+y*y)-.00002*sin(y*pi*3000/180)
 theta=atan2(y,x)-.000003*cos(x*pi*3000/180)
 return (z*sin(theta),z*cos(theta))
def gcjdelta(lat,lon):
 a=6378245.;e=0.006693421622965943
 x=lon-105;y=lat-35
 h=(20*sin(6*x*pi)+20*sin(2*x*pi))*2/3
 dy=-100+2*x+3*y+0.2*y*y+0.1*x*y+0.2*sqrt(abs(x))+h+(20*sin(y*pi)+40*sin(y*pi/3)+160*sin(y*pi/12)+320*sin(y*pi/30))*2/3
 dx=300+x+2*y+0.1*x*x+0.1*x*y+0.1*sqrt(abs(x))+h+(20*sin(x*pi)+40*sin(x*pi/3)+150*sin(x*pi/12)+300*sin(x*pi/30))*2/3
 f=radians(lat);a1=1-e*sin(f)**2;a2=sqrt(a1)
 return (dy*180/(a*(1-e)/(a1*a2)*pi),dx*180/(a/a2*cos(f)*pi))
def wgsgcj(lat,lon):
 dy,dx=gcjdelta(lat,lon)
 return lat+dy,lon+dx
def gcjwgs(lat,lon):
 a,b=lat,lon
 for _ in range(4):
  dy,dx=gcjdelta(a,b)
  a=lat-dy;b=lon-dx
 return a,b
def gcj2wgs(x,y):
 a,b=gcjwgs(y,x)
 return b,a
def distance(a,b):
 la,lo=a;lb,lp=b
 return hypot((lo-lp)*cos(radians((la+lb)/2)),la-lb)*111195
