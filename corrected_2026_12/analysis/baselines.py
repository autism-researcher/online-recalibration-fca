"""All update rules on the same segments (parts of Tables 7, 8 and 10, Table S8), with segment and recording bootstraps.

    python baselines.py STREAMS OUT_DIR

STREAMS holds compact/, compact_causal/ and recordings.npz (see ../README.md). Writes base.json and episodes_ttc15.csv.
"""
import sys,json,os,glob
from rules import *
from collections import defaultdict
from multiprocessing import Pool
from winq import winq
B,OUT=sys.argv[1]+'/',sys.argv[2]+'/'; os.makedirs(OUT,exist_ok=True)
d={c:fp.load_compact(c,B+'compact_causal',W,B+'compact') for c in HZ}; SG=list(segs(d))
THR=np.quantile(np.concatenate([d[c]['R'][s][WARM:] for c,i,s in SG]),.98)
# constant threshold per corpus, learned on the other half of the RECORDINGS (sorted, alternating)
rz=np.load(B+'recordings.npz'); RI={}; CT={}
for c in d:
    RI[c]=np.unique(rz[c],return_inverse=True)[1]; fo=RI[c][d[c]['tid']]%2; q=[np.quantile(d[c]['R'][fo!=f],.9) for f in(0,1)]; CT[c]=np.where(fo==0,q[0],q[1])
def U(S,tau):
    u=winq(S,NS,1-tau,0,1,50);u[:50]=np.quantile(S[:50],1-tau);return u
DG={'TTC<1.5':lambda T,D:np.isfinite(T)&(T<1.5),'TTC<1.0':lambda T,D:np.isfinite(T)&(T<1.),'TTC<3':lambda T,D:np.isfinite(T)&(T<3),'DRAC>3.4':lambda T,D:D>3.4,'DRAC>7.5':lambda T,D:D>7.5}
def job(j):
    c,i,s=SG[j];x=d[c];S=x['R'][s];tid=x['tid'][s];q=lambda t:np.quantile(S[:WIN],1-t);u=U(S,.1)
    A=dict(fixed=np.full(SEG,q(.1)),online=onl(S,q(.1),.05,.1),clamp=clp(S,u,q(.1),.05,.1,.02),small_step=onl(S,q(.1),.002,.1),small_step_138=onl(S,q(.138),.002,.138),
      online_138=onl(S,q(.138),.05,.138),level_ACI=realaci(S,NS,.005,.1),U_alone=u,const_heldout=CT[c][s])
    Bt=winq(S,WIN,.9,1,10,WIN);k=np.zeros(SEG,bool);k[WARM:]=1;cp=(S>THR)&k;out={}
    E={n:fp.episodes(f(x['ttc'][s],x['drac'][s]),tid,WARM) for n,f in DG.items()}
    for n,b in A.items():
        act=S>b;m=fp.calib(S,b,Bt,WARM,WIN,.1);r=dict(dev=m[0],up=m[1],rate=act[k].mean(),cm=(cp&~act).sum(),cn=cp.sum(),fa=(~cp&k&act).sum(),fn=(~cp&k).sum())
        for l,e in E.items():
            z=fp.ep_counts(act,e,tid,HZ[c]); r[l]=[z['n'],z['missed'],z['multi'],z['released']]
            r.setdefault('pe',{})[l]=[(int(RI[c][tid[a]]),)+tuple(fp.ep_counts(act,[(a,b2)],tid,HZ[c])[k] for k in('n','missed','multi','released')) for a,b2 in e]
            if l=='TTC<1.5': r['per_ep']=[(int(RI[c][tid[a]]),)+tuple(fp.ep_counts(act,[(a,b2)],tid,HZ[c])[k] for k in('n','missed','multi','released')) for a,b2 in e]
        out[n]=r
    return c,out
if __name__=='__main__':
    job(0)
    with Pool(4) as p: RS=p.map(job,range(len(SG)),chunksize=8)
    N=len(RS); print('segments',{c:sum(r[0]==c for r in RS) for c in HZ},'composite threshold',round(THR,4)); rng=np.random.default_rng(0); I=rng.integers(0,N,(2000,N)); rec={}
    for n in RS[0][1]:
        g=lambda k:np.array([r[1][n][k] for r in RS],float); e={l:g(l) for l in DG}
        rec[n]=dict(e=e,**{k:g(k) for k in('dev','up','rate','cm','cn')})
        f=lambda l:f"{l} n={e[l][:,0].sum():.0f} miss {e[l][:,1].sum()/max(1,e[l][:,0].sum()):.3f} rel {e[l][:,3].sum():.0f}/{e[l][:,2].sum():.0f}={e[l][:,3].sum()/max(1,e[l][:,2].sum()):.3f}"
        print(f"{n:15s} rate {g('rate').mean():.3f} dev {g('dev').mean():.4f} UP {g('up').mean():.3f} compmiss {g('cm').sum()/g('cn').sum():.4f} FA {g('fa').sum()/g('fn').sum():.3f} | "+' | '.join(f(l) for l in DG))
    c=np.array([r[0] for r in RS]);
    for n in('online','clamp'): print('  TTC<1.5 released by corpus',n,{k:'%d/%d'%tuple(rec[n]['e']['TTC<1.5'][c==k][:,[3,2]].sum(0)) for k in HZ})
    def ci(a,b,l,num,den):
        r=lambda n:rec[n]['e'][l][:,num][I].sum(1)/np.maximum(1,rec[n]['e'][l][:,den][I].sum(1)); return np.round(100*np.quantile(r(a)-r(b),[.025,.5,.975]),2)
    for b in('online','small_step','small_step_138','U_alone','const_heldout','level_ACI'):
        print('  clamp minus',b,'(points, 95% segment bootstrap): release',ci('clamp',b,'TTC<1.5',3,2),'missed',ci('clamp',b,'TTC<1.5',1,0),'UP',np.round(np.quantile((rec['clamp']['up']-rec[b]['up'])[I].mean(1),[.025,.5,.975]),3))
    # recording-level bootstrap: resample recordings within each corpus, keep every episode of a drawn recording
    RC={}
    for n in RS[0][1]:
        T={c:np.zeros((RI[c].max()+1,4)) for c in HZ}
        for c0,o in RS:
            for e in o[n]['per_ep']: T[c0][e[0]]+=e[1:]
        RC[n]=T; assert np.allclose(sum(t.sum(0) for t in T.values()),rec[n]['e']['TTC<1.5'].sum(0))
    rng=np.random.default_rng(0); DR={c:rng.integers(0,len(RC['clamp'][c]),(2000,len(RC['clamp'][c]))) for c in HZ}
    B2={n:sum(RC[n][c][DR[c]].sum(1) for c in HZ) for n in RC}
    for b in('online','fixed','small_step','small_step_138','U_alone','const_heldout','level_ACI'):
        q=lambda i,j:np.round(100*np.quantile(B2['clamp'][:,i]/np.maximum(1,B2['clamp'][:,j])-B2[b][:,i]/np.maximum(1,B2[b][:,j]),[.025,.5,.975]),2)
        print('  RECORDING bootstrap clamp minus',b,'release',q(3,2),'missed',q(1,0))
    for l in('DRAC>3.4','DRAC>7.5'):
        for n in('online','clamp','U_alone','fixed','const_heldout'): print('  ',l,'released by corpus',n,{k:'%d/%d'%tuple(rec[n]['e'][l][c==k][:,[3,2]].sum(0)) for k in HZ})
        T2={}
        for n in RS[0][1]:
            T={q:np.zeros((RI[q].max()+1,4)) for q in HZ}
            for c0,o in RS:
                for e in o[n]['pe'][l]: T[c0][e[0]]+=e[1:]
            T2[n]=sum(T[q][DR[q]].sum(1) for q in HZ)
        for b in('online','fixed','small_step','small_step_138','U_alone','const_heldout','level_ACI'):
            q=lambda i,j:np.round(100*np.quantile(T2['clamp'][:,i]/np.maximum(1,T2['clamp'][:,j])-T2[b][:,i]/np.maximum(1,T2[b][:,j]),[.025,.5,.975]),2)
            print('  ',l,'RECORDING bootstrap clamp minus',b,'release',q(3,2),'missed',q(1,0),'| segment bootstrap release',ci('clamp',b,l,3,2),'missed',ci('clamp',b,l,1,0))
    ep=[dict(corpus=c0,arm=n,recording=e[0],n=int(e[1]),missed=int(e[2]),multi=int(e[3]),released=int(e[4]),segment=j) for j,(c0,o) in enumerate(RS) for n in o for e in o[n]['per_ep']]
    import csv
    with open(OUT+'episodes_ttc15.csv','w',newline='') as fh: q=csv.DictWriter(fh,ep[0].keys()); q.writeheader(); q.writerows(ep)
    out={}
    for n in rec:
        out[n]={}
        for g in('all',*HZ,'no_ngsim'):
            m=np.ones(N,bool) if g=='all' else (c!='ngsim' if g=='no_ngsim' else c==g)
            out[n][g]={l:np.array(rec[n]['e'][l])[m].sum(0).tolist() for l in DG}|{k:float(rec[n][k][m].mean()) for k in('dev','up','rate')}|dict(compmiss=float(rec[n]['cm'][m].sum()/max(1,rec[n]['cn'][m].sum())),fa=float(np.array([r[1][n]['fa'] for r in RS])[m].sum()/np.array([r[1][n]['fn'] for r in RS])[m].sum()))
    json.dump(dict(threshold=float(THR),segments=N,arms=out),open(OUT+'base.json','w'),indent=1)
