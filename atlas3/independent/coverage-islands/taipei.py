from current import *
from urllib.parse import quote
sites.update(indie='https://indiebookshop.tw/',readtw='https://www.openbook.org.tw/',tofu='https://ifoodie.tw/best/'+quote('台北市')+'/'+quote('豆花森'),books='https://www.accupass.com/search?keyword='+quote('左轉有書'))
if __name__=='__main__':run(['readtw','tofu','books'])
