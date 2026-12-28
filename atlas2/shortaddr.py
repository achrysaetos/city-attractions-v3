from finish import *
c=sys.argv[1];d=all_rows(c);rr=candidates(c,d);s=int(sys.argv[2]);e=int(sys.argv[3])
for a in rr[s-1:e]:
 adr=a.get('addr') or '';adr=re.sub(r'(Japan, 〒[\d-]+ (Kyoto|Osaka|Tokyo), |,? ?[^ ,]+ Ward,? |, (Osaka|Tokyo|Kyoto),? [0-9-]+, Japan|, Japan|, ?Taiwan|,? (Hong Kong|Singapore)(,? [0-9]+)?$)',' ',adr)
 print(a['key'],a['name'][:20],adr.strip()[:48],((a.get('website') or '').split('/')+['','',''])[2][:22])
