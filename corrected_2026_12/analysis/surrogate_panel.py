"""Score-exceedance and surrogate-measure panel for every rule, pooled, per corpus and without NGSIM.

    python surrogate_panel.py STREAMS OUT_DIR      (writes panel.json)
"""
from baselines import *
DG={k:v for k,v in DG.items() if k!='TTC<3'}
def j3(j):
    c,i,s=SG[j];x=d[c];S=x['R'][s];tid=x['tid'][s];q=lambda t:np.quantile(S[:WIN],1-t);u=U(S,.1);k=np.zeros(SEG,bool);k[WARM:]=1;cp=(S>THR)&k
    A={'fixed':S>q(.1),'online':S>onl(S,q(.1),.05,.1),'online14':S>onl(S,q(.14),.05,.14),'small':S>onl(S,q(.1),.002,.1),'small138':S>onl(S,q(.138),.002,.138),'level':S>realaci(S,NS,.005,.1),'cp25':None,'U':S>u,'const':S>CT[c][s],'clamp':S>clp(S,u,q(.1),.05,.1,.02),'aeb':x['ttc_live'][s]<2}
    b=fp.cusum(S,q(.1),.1,WIN,6.,.25); A['cp25']=S>(b[0] if isinstance(b,tuple) else b); o={}
    for n,a in A.items():
        r=[a[k].sum(),k.sum(),(cp&~a).sum(),cp.sum(),(k&~cp&a).sum(),(k&~cp).sum()]
        for l,f in DG.items():
            g=f(x['ttc'][s],x['drac'][s])&k; z=fp.ep_counts(a,fp.episodes(g,tid,WARM),tid,HZ[c]); r+=[(g&~a).sum(),g.sum(),(k&~g&a).sum(),(k&~g).sum(),z['missed'],z['n'],z['released'],z['multi'],z['full']]
        o[n]=np.array(r,float)
    return c,o
if __name__=='__main__':
    with Pool(4) as p: R=p.map(j3,range(len(SG)),chunksize=8)
    out={}; cs=np.array([r[0] for r in R])
    for g,m in(('all',cs!=''),('noNG',cs!='ngsim'),('highd',cs=='highd'),('waymo',cs=='waymo')):
        I=np.random.default_rng(0).integers(0,m.sum(),(2000,m.sum()))
        for n in R[0][1]:
            M=np.array([r[1][n] for r in R])[m]; T=M.sum(0); B=M[I].sum(1); P=[(0,1,'rate'),(2,3,'cmiss'),(4,5,'cfa')]
            for a,l in enumerate(DG): o=6+9*a; P+=[(o,o+1,l+' stepmiss'),(o+2,o+3,l+' fa'),(o+4,o+5,l+' epmiss'),(o+6,o+7,l+' rel'),(o+8,o+5,l+' full')]
            out[g+'|'+n]={k:[T[a]/max(1,T[b]),*np.quantile(B[:,a]/np.maximum(1,B[:,b]),[.025,.975]),T[a],T[b]] for a,b,k in P}
    json.dump(out,open(OUT+'panel.json','w'))
    for k,v in out.items():
        if k[:3] in('all','noN'): print(k,' '.join(f"{a}={x[0]:.3f}[{x[1]:.3f},{x[2]:.3f}]" for a,x in v.items()))
