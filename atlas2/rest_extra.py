from ctmore import *
def supplement_food(city,f):
 rows=ct_rows(city,'r')+supplementary(city,'r')
 filtered=[x for x in rows if x.get('commentScore',0)>=4.4 and x.get('commentCount',0)>=100]
 ct_fetch_detail(city,sorted(filtered,key=rawscore,reverse=True),f)
if __name__=='__main__':supplement_food('sh',Fetch(2.0))
