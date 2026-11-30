import csv,sys,json,os
from math import factorial
def comb(n,k): return factorial(n)//(factorial(k)*factorial(n-k))
def mcnemar(b,c):
    n=b+c
    if n==0: return 1.0
    k=min(b,c); p=sum(comb(n,i) for i in range(k+1))/2**n
    return min(1.0,2*p)
D=sys.argv[1]; INV={4,7,15,20,24,32,34,40,45,46,47}
out={}
for run in ['A','B','A_exo']:
    R=list(csv.DictReader(open(os.path.join(D,f'full_cross_{run}_summary.csv'))))
    by={}
    for r in R: by[(r['arm'],int(r['seed']))]=r
    seeds=sorted({int(r['seed']) for r in R}); res={'n_seeds':len(seeds)}
    for arm in ['none','fixed','online','clamp','aeb']:
        rows=[by[(arm,s)] for s in seeds if (arm,s) in by]
        res[arm]={'n':len(rows),'coll':sum(int(r['collision'] or 0) for r in rows),
          'reached':sum(1 for r in rows if r['onset_t'] not in ('',None)),
          'status':{st:sum(1 for r in rows if r['status']==st) for st in {r['status'] for r in rows}},
          'coll_invalid':sorted(int(r['seed']) for r in rows if int(r['collision'] or 0) and int(r['seed']) in INV)}
    # paired clamp vs online on all seeds, as recorded
    b=c=0; bw=cw=0
    for s in seeds:
        cl=int(by[('clamp',s)]['collision'] or 0); on=int(by[('online',s)]['collision'] or 0)
        b+= cl and not on; c+= on and not cl
        # worst case: every invalid seed counted as a clamp collision and online non-collision
        clw = 1 if s in INV else cl; onw = 0 if s in INV else on
        bw+= clw and not onw; cw+= onw and not clw
    res['mcnemar_recorded']={'clamp_only':b,'online_only':c,'p':mcnemar(b,c)}
    res['mcnemar_worstcase']={'clamp_only':bw,'online_only':cw,'p':mcnemar(bw,cw)}
    out[run]=res
print(json.dumps(out,indent=1))
