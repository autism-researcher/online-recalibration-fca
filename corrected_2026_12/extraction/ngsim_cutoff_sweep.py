"""NGSIM denoising sweep on corrected data (one vehicle per track, bumper gap, offline features). 
usage: ngsim_cutoff_sweep.py CUT_HZ|raw   -> WORK/cutoff_<CUT>.npz; then ../analysis/cutoff_table.py"""
import sys,json,numpy as np,pandas as pd,multiprocessing as mp
from config import WORK,weights
from src.features import ngsim as ng; import ngsim_io as eo
cut=None if sys.argv[1]=='raw' else float(sys.argv[1]); _b=ng.butterworth_position
ng.butterworth_position=(lambda x,fs,cutoff_hz=2.0,order=3: x if cut is None else _b(x,fs,cutoff_hz=cut,order=order))
def one(i):
    g=GR[TIDS[i]].sort_values('Frame_ID').reset_index(drop=True); f,t,ok,r=ng.extract_features(g,frame_index=IDX)
    if not ok or f is None: return None
    c=lambda k:g[k].to_numpy(float); gap=c('Space_Headway')*.3048; lead=c('Preceding'); net=gap-c('Ll')*.3048; dv=(c('v_Vel')-c('Lv'))*.3048
    o=(lead>0)&(gap>0); G=np.where(o,np.maximum(net,0),60.)
    with np.errstate(all='ignore'): T=np.where(o&(net>0)&(dv>.05),G/dv,np.inf)
    f=f.copy(); f[:,5]=np.where(np.isfinite(T),np.clip((8-np.where(np.isfinite(T),T,1e6))/7.5,0,1),0); f[:,6]=np.clip((60-G)/58,0,1)
    f[:,4]=np.clip(c('LO')/1.5,0,1); return f@W
if __name__=='__main__':
    W=np.asarray(weights()['weights'],float)
    df=eo.load(); df['rec']=df.Global_Time-100*df.Frame_ID; k=['Location','rec','Frame_ID','Vehicle_ID']; df=df.drop_duplicates(k)
    L=df[k+['v_Vel','v_Length']].rename(columns={'Vehicle_ID':'Preceding','v_Vel':'Lv','v_Length':'Ll'}); df=df.merge(L,on=['Location','rec','Frame_ID','Preceding'],how='left')
    p0=np.load(WORK+'ngsim_prep.npz'); LC=np.array(['i-80','lankershim','peachtree','us-101']); df=df.merge(pd.DataFrame(dict(Location=LC[p0['loc']],rec=p0['rec'],Frame_ID=p0['frame'],Vehicle_ID=p0['veh'],LO=p0['lane_off'])),on=k,how='left'); assert df.LO.notna().all()
    df['Location']=df.Location+'|'+df.rec.astype(str); IDX=eo.frame_index(df,'Frame_ID'); GR=dict(list(df.groupby(['Location','Vehicle_ID'])))
    TIDS=[a for a,g in GR.items() if len(g)>=50]; idx=np.arange(len(TIDS)); np.random.default_rng(42).shuffle(idx); out=[]; n=0
    with mp.get_context('fork').Pool(4) as p:
        for r in p.imap(one,idx,chunksize=8):
            n+=1
            if r is None: continue
            out.append(r)
            if len(out)>=5000: break
    np.savez(WORK+f'cutoff_{sys.argv[1]}.npz',R=np.concatenate(out)); print('cutoff',sys.argv[1],'tried',n,'steps',sum(map(len,out)))
