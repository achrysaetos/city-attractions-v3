from assist import *
def cleanup():
 c='tw';d=all_rows(c)
 drop=[];flag=[]
 for a in candidates(c,d)[:545]:
  n=a['name']
  if re.search('可樂旅遊|Tour(s| Guide)?$|travel service|tour agency|travel agency|sightseeing tour|tour operator|^Gym$|^bank$|mobile phone repair|electronics repair|beauty salon|fitness center|^clinic|^Hotel$|^Apartment|^Dental|^real estate|health consultant|Photo studio|^Bridal|^Wedding|Medical clinic|^Lodging|^Parking |^IT service|^Home goods|^Dental|^Veterinary|^tutoring|^household goods|^school$|Service area|car rental|^real estate|baby store|^car dealer|^Showroom|^Motor|^automobile|^travel lounge',primary(a)+' '+n if re.search('可樂旅遊',n) else primary(a),re.I) and a['key'] not in ('w79601','w7072','w1804564','w6272122'):
   flag.append((a['key'],n[:24],primary(a)[:23]))
 for a in flag:print(*a)
 if len(sys.argv)>1:
  print('chains')
  chain(c,Path('edits/tw.patterns').read_text())
if __name__=='__main__':cleanup()
