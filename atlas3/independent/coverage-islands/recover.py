from current import *
for name,k in [('apj','8181961'),('malabar','8523271'),('ammakase','17396490'),('notes','19118102'),('asylum','13504077'),('ju','17396477')]:
 p=root/f'independent/recover/sg-d{k}.json'
 sites[name]=read(p)['record']['website'].replace('http://','https://')
sites.update(feliz2='https://felizyau.com/',brassdist='https://brassliondistillery.com/pages/distillery-tour',douhua=next(u for n,u in read(base/'xinyi.json')['links'] if n=='豆花森'))
if __name__=='__main__':run(['apj','ju','brassdist','ammakase','douhua','asylum','notes','malabar','feliz2'])
