import collections, pathlib
for city in ('ky','os','ty'):
    groups=[]
    for row in pathlib.Path(city+'.intent').read_text().splitlines():
        if row in 'ASFER':
            cat=row
            continue
        name,*aka=row.split('|')
        groups.append((cat,name,'|'.join(aka)))
    pathlib.Path(city+'.seeds.tsv').write_text(''.join('\t'.join(v)+'\n' for v in groups))
    print(city,len(groups),collections.Counter(x[0] for x in groups))
