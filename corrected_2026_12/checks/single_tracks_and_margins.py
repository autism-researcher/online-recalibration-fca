"""The main rules written a second time in plain Python (no code shared with ../analysis), and the single-track test.

    python single_tracks_and_margins.py STREAMS OUT_JSON

1. All 15,000-step segments: missed and released TTC<1.5 s episodes for four margins m, evaluated from step 1,500.
2. NGSIM tracks of at least 1,000 steps, each run alone and evaluated from step 600, with intervals from 10,000
   resamples of the recordings (Table S10). Exploratory: chosen after the main results were known.
"""
import bisect,json,os,sys
import numpy as np
from multiprocessing import Pool
TAU=.1
def q(s):
    h=(len(s)-1)*(1-TAU);k=int(h);return s[k]+(h-k)*(s[min(k+1,len(s)-1)]-s[k])
def sim(R,B0,ms,Ns=2500,small=False):
    n=len(R);win=[];first=q(sorted(R[:50]));b=B0;bs=B0;bc=[B0]*len(ms)
    out={k:np.zeros(n,bool) for k in ['fixed','online','U','small']+[('c',m) for m in ms]}
    for t in range(n):
        r=R[t];u=first if t<50 else q(win)
        out['fixed'][t]=r>B0;out['U'][t]=r>u
        i=r>b;out['online'][t]=i;b=min(1,max(0,b+.05*(i-TAU)))
        i=r>bs;out['small'][t]=i;bs=min(1,max(0,bs+.002*(i-TAU)))
        for j,m in enumerate(ms):
            i=r>min(bc[j],u+m);out[('c',m)][t]=i;bc[j]=min(1,max(0,bc[j]+.05*(i-TAU)))
        if len(win)==Ns: del win[bisect.bisect_left(win,R[t-Ns])]
        bisect.insort(win,r)
    return out
def episodes(d,tid):
    cur=[]
    for t in range(len(d)):
        if d[t] and cur and tid[t]==tid[cur[-1]] and cur[-1]==t-1: cur.append(t)
        else:
            if cur: yield cur
            cur=[t] if d[t] else []
    if cur: yield cur
def tally(out,d,tid):
    T={k:[0,0,0,0] for k in out}
    for e in episodes(d,tid):
        for k in out:
            f=[bool(out[k][t]) for t in e];T[k][0]+=1;T[k][1]+=not any(f)
            if len(e)>1: T[k][2]+=1;T[k][3]+=any(a and not c for a,c in zip(f,f[1:]))
    return T
def job(a):
    kind,R,ttc,tid=a;ev=600 if kind=='s' else 1500
    ms=[.02] if kind=='s' else [0,.01,.02,.04]
    o=sim(list(map(float,R)),float(np.percentile(R[:600],90)),ms);d=ttc<1.5;d=d.copy();d[:ev]=False
    return kind,tally(o,d,tid),{k:float(v[ev:].mean()) for k,v in o.items()}
if __name__=='__main__':
    B=sys.argv[1]; J=[]; G=[]; rec=np.load(os.path.join(B,'recordings.npz'))
    for c in ['highd','ngsim','waymo']:
        z=np.load(os.path.join(B,'compact_causal',c+'_part00.npz')); R,I=z['R'],z['tid']; T=np.load(os.path.join(B,'compact',c+'_part00.npz'))['ttc']
        for s in range(len(R)//15000):
            a=slice(s*15000,s*15000+15000); J.append(('m',R[a],T[a],I[a])); G.append(None)
        if c=='ngsim':
            u,st,ct=np.unique(I,return_index=True,return_counts=True)
            for v,a,n in zip(u,st,ct):
                if n>=1000: J.append(('s',R[a:a+n],T[a:a+n],I[a:a+n])); G.append(str(rec['ngsim'][v]))
    with Pool() as p: Z=p.map(job,J,chunksize=8)
    out={}
    for kind,title in (('m','segments'),('s','single_tracks')):
        zz=[z for z in Z if z[0]==kind]; gg=[g for g,z in zip(G,Z) if z[0]==kind]; o=out[title]={'n':len(zz)}; print(title,len(zz))
        rs=sorted(set(gg)) if kind=='s' else []; K=list(zz[0][1])
        if rs:
            A=np.zeros((len(rs),len(K),4))
            for g,z in zip(gg,zz):
                for j,k in enumerate(K): A[rs.index(g),j]+=z[1][k]
            A=A[A[:,0,0]>0]; D=A[np.random.default_rng(0).integers(0,len(A),(10000,len(A)))].sum(1)
        for j,k in enumerate(K):
            t=np.sum([z[1][k] for z in zz],0).tolist(); name=k if isinstance(k,str) else f'clamp_m{k[1]}'
            q=o[name]=dict(episodes=t[0],missed=t[1],multi=t[2],released=t[3],missed_pct=100*t[1]/t[0],released_pct=100*t[3]/t[2],rate=float(np.mean([z[2][k] for z in zz])))
            if rs: q['missed_ci']=np.percentile(100*D[:,j,1]/D[:,j,0],[2.5,97.5]).tolist(); q['released_ci']=np.percentile(100*D[:,j,3]/D[:,j,2],[2.5,97.5]).tolist()
            print(' ',name,{a:(np.round(b,1).tolist() if a!='rate' else round(b,3)) for a,b in q.items()})
    json.dump(out,open(sys.argv[2],'w'),indent=1)
