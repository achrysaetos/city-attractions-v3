from current import *
from urllib.parse import quote
sites.update(xinyi='https://ifoodie.tw/explore/'+quote('台北市')+'/list/'+quote('豆花森'),feliz='https://www.felizyau.com/')
if __name__=='__main__':run(['xinyi','feliz'])
