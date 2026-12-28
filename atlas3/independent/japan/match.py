import math,re,sys,json,unicodedata as u,collections,pathlib
def norm(t):
    return ''.join(k for k in u.normalize('NFKC',u.normalize('NFD',t.lower()).replace('\u0304','')) if k.isalnum()).replace("ou","o").replace('oo','o')
def grams(t):
    return {t[i:i+2] for i in range(len(t)-1)}
def reduce(t):
    return norm(re.sub(r'\b(kyoto|osaka|tokyo|temple|shrine|street|arcade|honten|main|market|shopping|area|garden|district|the|park|and|restaurant|dori|building|river|shop)\b','',t,flags=re.I))
def load(z):
    data=json.load(open('../../'+('pool' if z=='ty' else 'candidate')+'/'+z+'.json'))
    seeds=[a.split('\t') for a in pathlib.Path(z+'.seeds.tsv').read_text().splitlines()]
    return data,seeds
if __name__=='__main__':
    for z in sys.argv[1:]:
        data,seeds=load(z)
        forms=collections.defaultdict(set)
        def parse(i,t):
            t=t.strip()
            if not t: return
            for raw in dict.fromkeys([t,*re.split(r'[()（）/•【】]| - ',t)]):
                if len(raw)<2: continue
                ss=norm(raw)
                if len(ss)>1: forms[ss].add(i)
        for i,a in enumerate(data):
            for t in [a['name'],a['native'],*a['alt'],*[h.get('name') or '' for h in a['obs']]]:
                parse(i,t)
        idx=collections.defaultdict(list)
        g={k:grams(k) for k in forms}
        for k,b in g.items():
            for f in b: idx[f].append(k)
        wt=collections.defaultdict(lambda:math.log(len(forms)),{f:math.log(len(forms)/(len(v)+1)) for f,v in idx.items()})
        sums={k:sum(wt[q] for q in b) for k,b in g.items()}
        out=[]
        for j,(cat,en,ja) in enumerate(seeds,1):
            results=collections.defaultdict(float)
            for seed,bonus in dict.fromkeys([(norm(en),1.03),*[(norm(t),1.01) for t in ja.split('|')],(reduce(en),0.94)]):
                if not seed: continue
                b=grams(seed); val=sum(wt[q] for q in b)
                for k in {s for f in b for s in idx[f]}:
                    if seed==k: sc=1
                    elif seed in k or k in seed:
                        ratio=min(len(k),len(seed))/max(len(k),len(seed))
                        sc=.64+.35*ratio
                    else:
                        x=sum(wt[q] for q in g[k]&b)
                        r=x/max(1,sums[k]); p=x/max(1,val)
                        sc=.52*math.sqrt(p*r)+.34*max(p,r)+.10*(k[:3]==seed[:3])
                    sc*=bonus
                    if sc<.24: continue
                    for i in forms[k]:
                        results[i]=max(results[i],sc)
            best=sorted(results.items(),key=lambda x:(-x[1],x[0]))[:9]
            out.append([(i,round(s,2)) for i,s in best])
        pathlib.Path(z+'.matches.json').write_text(json.dumps(out))
        with open(z+'.match','w') as f:
            for i,((cat,en,ja),guess) in enumerate(zip(seeds,out),1):
                v=guess[0][1] if guess else 0
                print(f'{i} {en}',*['%d %s%s'%(ix,data[ix]['name'][:56], ' ('+data[ix]['area']+')' if data[ix]['area'] else '') for ix,s in guess[:4] if s>max(.32,min(.50,v-.30)) and s>v-.34],sep=' / ',file=f)
