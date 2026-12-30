"""Read the packed NGSIM files and index the vehicle positions of every frame."""
import numpy as np,pandas as pd
from config import PACKED as D
LOC=['i-80','lankershim','peachtree','us-101']
def load():
    out=[]
    for l in LOC:
        z=np.load(D+f'ngsim_{l}.npz'); d=pd.DataFrame({k:z[k] for k in z.files}); d['Location']=l; out.append(d)
    return pd.concat(out,ignore_index=True)
def frame_index(df,keys):
    """same content as build_frame_index, built by slicing"""
    out={}
    for l,d in df.groupby('Location',sort=False):
        k=d[keys].to_numpy(); o=np.argsort(k,kind='stable'); k=k[o]
        P=np.column_stack([d.Local_X.to_numpy(float)*.3048,d.Local_Y.to_numpy(float)*.3048])[o]
        c=np.r_[0,np.flatnonzero(np.diff(k))+1,len(k)]
        for a,b in zip(c[:-1],c[1:]): out[(l,int(k[a]))]=P[a:b]
    return out
