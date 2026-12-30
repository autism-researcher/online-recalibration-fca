"""Rolling-window quantile (linear interpolation)."""
import numpy as np
from numba import njit
@njit
def winq(R,n0,p,incl,stride,t0):
    """linear-interp p-quantile of last n0 scores; incl=1 window ends at t else t-1"""
    T=len(R);o=np.full(T,np.nan);b=np.empty(n0+2);n=0;last=np.nan
    for t in range(T):
        if not incl:
            if n>=t0 and (t%stride==0):
                h=(n-1)*p;k=int(h);last=b[k]+(h-k)*((b[k+1] if k+1<n else b[k])-b[k])
            o[t]=last
        if n==n0:
            j=np.searchsorted(b[:n],R[t-n0]);b[j:n-1]=b[j+1:n].copy();n-=1
        j=np.searchsorted(b[:n],R[t]);b[j+1:n+1]=b[j:n].copy();b[j]=R[t];n+=1
        if incl:
            if n>=t0 and ((t-t0+1)%stride==0):
                h=(n-1)*p;k=int(h);last=b[k]+(h-k)*((b[k+1] if k+1<n else b[k])-b[k])
            o[t]=last
    return o
