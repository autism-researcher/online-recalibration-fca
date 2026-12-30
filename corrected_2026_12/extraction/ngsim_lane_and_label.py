"""NGSIM per-step table: recording key, leader join, measured lane centre, offline label TTC. Output ngsim_prep.npz (sorted by location, recording, vehicle, frame)."""
import numpy as np
from config import PACKED as D,WORK
from scipy.signal import butter, filtfilt, lfilter, lfilter_zi
FT=.3048
LOC=['i-80','lankershim','peachtree','us-101']; b,a=butter(3,2/5); ZI=lfilter_zi(b,a)
def caus(x):
    for _ in range(2): x=lfilter(b,a,x,zi=ZI*x[0])[0]
    return x
def lane_centre(X,Y,L,trk):
    run=np.cumsum(np.r_[True,(np.diff(trk)!=0)|(np.diff(L)!=0)])-1; s=np.flatnonzero(np.r_[True,np.diff(run)>0]); e=np.r_[s[1:],len(X)]-1
    dy=Y[e]-Y[s]; dx=X[e]-X[s]; d=np.where(np.abs(dy)>=np.abs(dx),np.sign(dy),0)[run].astype(int)
    key=(L.astype(int)*3+d+1)*1000+(Y//10).astype(int); u,inv,c=np.unique(key,return_inverse=True,return_counts=True)
    oo=np.lexsort((X,inv)); st=np.r_[0,np.cumsum(c)[:-1]]; Xs=X[oo]; med=.5*(Xs[st+(c-1)//2]+Xs[st+c//2])
    ok=(L>0)&(L<100)&(d!=0)&(c[inv]>=100); return np.where(ok,np.abs(X-med[inv]),0.),ok
if __name__=='__main__':
    out=[]
    for li,l in enumerate(LOC):
        z=np.load(D+f'ngsim_{l}.npz'); q={k:z[k] for k in z.files}; off=q['Global_Time']-100*q['Frame_ID']
        o=np.lexsort((np.arange(len(off)),q['Frame_ID'],q['Vehicle_ID'],off)); q={k:v[o] for k,v in q.items()}; off=off[o]
        k=np.r_[True,(np.diff(off)!=0)|(np.diff(q['Vehicle_ID'])!=0)|(np.diff(q['Frame_ID'])!=0)]; q={i:v[k] for i,v in q.items()}; off=off[k]   # keep first of duplicates
        n=len(off); V=q['Vehicle_ID'].astype(np.int64); F=q['Frame_ID'].astype(np.int64); X=q['Local_X']*FT; Y=q['Local_Y']*FT
        ro=np.unique(off,return_inverse=True)[1].astype(np.int64); trk=np.cumsum(np.r_[True,(np.diff(ro)!=0)|(np.diff(V)!=0)])-1
        key=(ro*20000+F)*10000+V; P=q['Preceding'].astype(np.int64); kq=(ro*20000+F)*10000+P; so=np.argsort(key); p=np.clip(np.searchsorted(key[so],kq),0,n-1); hit=(P>0)&(key[so][p]==kq); J=np.where(hit,so[p],-1)
        vx=np.zeros(n); vy=np.zeros(n); ux=np.zeros(n); uy=np.zeros(n); st=np.flatnonzero(np.r_[True,np.diff(trk)>0]); en=np.r_[st[1:],n]
        for s,e in zip(st,en):
            if e-s<2: vx[s:e]=vy[s:e]=np.nan; continue
            t=F[s:e]*.1; g=lambda x:np.gradient(filtfilt(b,a,x[s:e]) if e-s>12 else x[s:e],t); vx[s:e]=g(X); vy[s:e]=g(Y)
            h=lambda x:np.r_[0,np.diff(caus(x[s:e]) if e-s>12 else x[s:e])/np.diff(t)]; ux[s:e]=h(X); uy[s:e]=h(Y)   # causal: forward filter twice, backward difference
        rx=X[J]-X; ry=Y[J]-Y; r=np.hypot(rx,ry); ll=q['v_Length'][J]*FT; gap=np.where(hit,r-ll,np.nan)
        cl=np.where(hit,-(rx*(vx[J]-vx)+ry*(vy[J]-vy))/np.maximum(r,.1),np.nan)
        cc=np.where(hit,-(rx*(ux[J]-ux)+ry*(uy[J]-uy))/np.maximum(r,.1),np.nan)
        with np.errstate(all='ignore'): lab=np.where(hit&(gap>0)&(cl>.05),gap/cl,np.inf)
        lo,ok=lane_centre(X,Y,q['Lane_ID'],trk); SH=q['Space_Headway']*FT; sh0=hit&(SH==0)
        print(l,n,'leader',hit.mean().round(3),'leader id without row',((P>0)&~hit).sum(),'SH=0 with leader row',sh0.sum(),'their position gap pct',np.percentile(gap[sh0],[1,5,50,95]).round(1) if sh0.any() else '','of them <10 m',(gap[sh0]<10).sum(),'label danger among them',(lab[sh0]<1.5).sum(),'all label danger',(lab<1.5).sum(),'offset undefined',(~ok).mean().round(3),'|SH gap-pos gap| p99',np.percentile(np.abs(SH-ll-gap)[hit&(SH>0)],99).round(2),flush=True)
        out.append(dict(loc=np.full(n,li,np.int8),rec=off,veh=V,frame=F,lane_off=lo,lane_ok=ok,lane_old=np.abs(X-(q['Lane_ID']-.5)*3.66),gap_pos=gap,ttc_label=lab,close_causal=cc,sh=SH,lead=P,lead_len=ll*hit))
    np.savez(WORK+'ngsim_prep.npz',**{k:np.concatenate([d[k] for d in out]) for k in out[0]})
