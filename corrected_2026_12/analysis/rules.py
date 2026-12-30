"""Update rules used by baselines.py: online update, clamp, level-based ACI."""
import os
import numpy as np
from numba import njit
import final_pipeline as fp
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'carla_weights.json')
SEG,WARM,WIN,NS=15000,1500,600,2500
HZ=dict(highd=25.,ngsim=10.,waymo=10.)
@njit
def onl(R,B0,g,tau):
    o=np.empty(len(R));B=B0
    for t in range(len(R)):
        o[t]=B; B=min(1.,max(0.,B+g*((1. if R[t]>B else 0.)-tau)))
    return o
@njit
def clp(R,U,B0,g,tau,m):
    o=np.empty(len(R));B=B0
    for t in range(len(R)):
        c=min(B,U[t]+m);o[t]=c
        B=min(1.,max(0.,B+g*((1. if R[t]>c else 0.)-tau)))
    return o
@njit
def realaci(R,ns,g,tau,t0=50):
    """Gibbs-Candes ACI: threshold = empirical (1-alpha_t)-quantile (ceil rank) of the last ns past scores;
    alpha_{t+1}=alpha_t+g*(tau-err_t). alpha<=0 -> window max (never infinite), alpha>=1 -> window min."""
    T=len(R);o=np.empty(T);a=tau
    s=np.sort(R[:t0].copy());buf=np.empty(ns+2);n=t0;buf[:t0]=s
    for t in range(T):
        k=int(np.ceil((1-a)*n))-1
        k=0 if k<0 else (n-1 if k>n-1 else k)
        o[t]=buf[k]; a=a+g*(tau-(1. if R[t]>o[t] else 0.))
        if t>=t0:
            if n==ns:
                j=np.searchsorted(buf[:n],R[t-ns]); buf[j:n-1]=buf[j+1:n].copy(); n-=1
            j=np.searchsorted(buf[:n],R[t]); buf[j+1:n+1]=buf[j:n].copy(); buf[j]=R[t]; n+=1
    return o
@njit
def dtpin(R,B0,tau,eta):
    G=np.array([.002,.005,.01,.02,.05,.1,.2]);K=len(G);Bi=np.full(K,B0);w=np.full(K,1./K);o=np.empty(len(R))
    for t in range(len(R)):
        o[t]=(w*Bi).sum()
        d=R[t]-Bi; l=np.where(d>0,(1-tau)*d,-tau*d)
        w=w*np.exp(-eta*l); w=(1-1/200)*w/w.sum()+(1/200)/K
        Bi=np.clip(Bi+G*((d>0)*1.-tau),0,1)
    return o
def segs(d):
    for c in d:
        for i in range(len(d[c]['R'])//SEG):
            yield c,i,slice(i*SEG,(i+1)*SEG)
