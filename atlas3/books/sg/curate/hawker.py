ss=[i for i in idlist('389-700',pub='SL')if 'Top 300 Hawkers' in idx()[i][6]]
pairs=[]
for n in ss:
 es=article(n).xpath('//*[contains(@class,"e-loop-item-")][.//h1]')
 for el in es:
  nm=string(el.xpath('.//h1')[0]); addr=string(el).partition(nm)[2].split(' Our Review')[0].split(' Order Now')[0].split(' Video')[0].strip()
  pairs.append((nm,addr))
assert len(pairs)==len(set(pairs))==300
G(389,'F',pairs,parts=ss[1:],date='2022',title='SETHLUI Top 300 Hawker Stalls Singapore 2022',take='300 named stalls with their listed locations. All fifteen parts counted as one list.',note='Older stall list. Postal codes, stall numbers, continued operation and relocations must be checked separately.')
