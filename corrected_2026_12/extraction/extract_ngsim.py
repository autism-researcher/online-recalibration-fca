"""NGSIM features. usage: extract_ngsim.py [SEED [NMAX]]   (default 42, 5000) -> WORK/ngsim_seed<SEED>.npz

Vehicle key = (location, recording, vehicle), recording = Global_Time - 100 x Frame_ID: NGSIM reuses vehicle numbers in
its recordings. Exact duplicate rows are removed. One pool, one shuffle, first NMAX tracks that pass the acceleration rule."""
import sys,time,numpy as np,pandas as pd,multiprocessing as mp
from config import WORK,weights
from src.features import ngsim as ng; from src import features_causal as fc
import ngsim_io as eo
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 42; NMAX=int(sys.argv[2]) if len(sys.argv)>2 else 5000; OUT=WORK+f'ngsim_seed{SEED}.npz'
KEY=['Location','Vehicle_ID']
def one(i):
    g=GR[TIDS[i]].sort_values('Frame_ID').reset_index(drop=True)
    f,t,ok,r=ng.extract_features(g,frame_index=IDX)
    if not ok or f is None: return i,None,r
    fcv,tc,_=fc.extract_ngsim(g,frame_index=IDX)
    g=g.drop_duplicates('Frame_ID',keep='first')
    c=lambda k:g[k].to_numpy(float)
    return i,(f@W,t,f[:,6],fcv@W,tc,fcv[:,6],c('Space_Headway')*.3048,c('Preceding'),(c('v_Vel')-c('Lv'))*.3048,c('Ll')*.3048,fcv[:,5],f[:,3]*(f[:,0]<.5/28),fcv[:,3]*(fcv[:,0]<.5/28)),r
if __name__=='__main__':
    t0=time.time(); W=np.asarray(weights()['weights'],float)
    df=eo.load(); df['rec']=df.Global_Time-100*df.Frame_ID; k=['Location','rec','Frame_ID','Vehicle_ID']
    L=df.drop_duplicates(k)[k+['v_Vel','v_Length']].rename(columns={'Vehicle_ID':'Preceding','v_Vel':'Lv','v_Length':'Ll'})
    n0=len(df); df=df.drop_duplicates(k,keep='first'); print('exact duplicate rows removed',n0-len(df))
    df=df.merge(L,on=['Location','rec','Frame_ID','Preceding'],how='left')
    df['Location']=df.Location+'|'+df.rec.astype(str)
    IDX=eo.frame_index(df,'Frame_ID'); GR=dict(list(df.groupby(KEY)))
    TIDS=[a for a,g in GR.items() if len(g)>=50]; idx=np.arange(len(TIDS)); np.random.default_rng(SEED).shuffle(idx)
    print('pool',len(TIDS),round(time.time()-t0),'s',flush=True); out=[]; ex={}
    with mp.get_context('fork').Pool(4) as p:
        for i,r,why in p.imap(one,idx,chunksize=8):
            if r is None: ex[why]=ex.get(why,0)+1; continue
            out.append((TIDS[i],r))
            if len(out)>=NMAX: break
    print('tracks',len(out),'excluded',ex,round(time.time()-t0),'s')
    names=['R','ttc','hw','Rc','ttcc','hwc','gap','lead','dv','ll','f6c','st0','st0c']
    tid=np.repeat(np.arange(len(out)),[len(r[0]) for _,r in out]); print('steps',len(tid),'segments',len(tid)//15000)
    np.savez(OUT,tid=tid,ids=np.array([f'{a}__{b}' for (a,b),_ in out]),**{n:np.concatenate([r[j] for _,r in out]) for j,n in enumerate(names)})
