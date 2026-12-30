"""highD and Waymo features from the packed files.

    python extract_highd_waymo.py highd|waymo new [NMAX] [SEED] [LEADER_RULE LANE_COLUMN]
Output: WORK/<corpus>[_s<SEED>][_<LEADER_RULE>][_lane<LANE_COLUMN>].npz (defaults: 5000 tracks, seed 42).
"new" = the corrected rules in ../DATA_RULES.md. "old" = code and sampling of versions 1.4.1 and earlier (reproduction test).
LEADER_RULE and LANE_COLUMN are used for the Waymo sensitivity runs only: cone_gap 0, cone_filt 0, path 3."""
import sys,glob,os,json,time,numpy as np,pandas as pd,multiprocessing as mp
from config import PACKED,WORK
from src.features import highd as hd; from src import features_causal as fc
from src.utils import load_weights,ema_filter,rolling_variance,normalize_upper as nu,normalize_inverse_range as ni
W,B=load_weights()
def pack(sp,a,j,sv,lo,ttc,h,de): return np.stack([nu(sp,B['speed']['max']),nu(a,B['acceleration']['max']),nu(j,B['jerk']['max']),nu(sv,B['steer_var']['max']),nu(lo,B['lane_offset']['max']),ni(ttc,B['ttc']['min'],B['ttc']['max']),ni(h,B['headway']['min'],B['headway']['max']),nu(de,B['density']['max'])],1)
# ---------------------------------------------------------------- highD
NUM=['x','y','width','height','xVelocity','yVelocity','xAcceleration','yAcceleration','dhw','precedingXVelocity']
def hload(path,new):
    z=np.load(path); d=pd.DataFrame({c:np.round(z[c].astype(float),2) for c in NUM}|{c:z[c] for c in ['frame','id','precedingId','laneId']})
    if new: d['x']+=d['width']/2; d['y']+=d['height']/2                         # box corner -> box centre (lane offset and density)
    return d,{'upperLaneMarkings':';'.join(map(repr,z['upper'].tolist())),'lowerLaneMarkings':';'.join(map(repr,z['lower'].tolist()))}
def hrec(a):
    """extract the wanted vehicles of one recording; vids=None gives the shuffled sequential rule of the published code"""
    path,vids,new=a; d,m=hload(path,new); ix=hd.build_frame_index(d); G={int(k):g for k,g in d.groupby('id')}; r={}
    for v in vids:
        g=G[v].sort_values('frame').reset_index(drop=True); f,t,ok,why=hd.extract_features(g,m,ix)
        if not ok or f is None: r[v]=why; continue
        c,tc,_=fc.extract_highd(g,m,ix); r[v]=(f@W,t,f[:,6],c@W,tc,c[:,6],c[:,5],c[:,4],g['frame'].to_numpy(),g['precedingId'].to_numpy(),g['laneId'].to_numpy(),f[:,3]*(f[:,0]<.5/28),c[:,3]*(c[:,0]<.5/28))
    return path,r
HN=['R','ttc','hw','Rc','ttcc','hwc','f6c','f5c','frame','lead','lane','st0','st0c']
def lengths(path): i=np.load(path)['id']; u,c=np.unique(i,return_counts=True); return [int(v) for v in u[c>=125]]
def highd(mode,D,N,seed):
    P=sorted(glob.glob(D+'/highd_*.npz')); rid=lambda p:int(os.path.basename(p)[6:8]); print('recordings',len(P)); rng=np.random.default_rng(seed)
    with mp.get_context('fork').Pool(4) as pool:
        LN=dict(zip(P,pool.map(lengths,P)))
        if mode=='old':
            order=[rid(p) for p in P]; rng.shuffle(order); want=[]; by={rid(p):p for p in P}
            for r in order:
                v=LN[by[r]]; idx=np.arange(len(v)); rng.shuffle(idx); want+=[(by[r],v[j]) for j in idx]
                if len(want)>N*1.03+50: break
        else:
            allk=[(p,v) for p in P for v in LN[p]]; idx=np.arange(len(allk)); rng.shuffle(idx); want=[allk[i] for i in idx[:int(N*1.03)+50]]; print('pool',len(allk))
        need={}
        for p,v in want: need.setdefault(p,[]).append(v)
        res=dict(pool.imap_unordered(hrec,[(p,v,mode=='new') for p,v in need.items()]))
    out=[]; ex={}
    for p,v in want:
        if len(out)>=N: break
        r=res[p][v]
        if isinstance(r,str): ex[r]=ex.get(r,0)+1
        else: out.append((f'{rid(p):02d}__{v}',r))
    assert len(out)==N or len(want)==sum(map(len,LN.values())),'candidate list too short'
    return out,ex,HN
# ---------------------------------------------------------------- Waymo
half=lambda L,Wd,ang:np.abs(L/2*np.cos(ang))+np.abs(Wd/2*np.sin(ang)); DT=.1
def scen(E,V,off,rule,laneq=0):
    """rule: 'old' published; 'path' corrected leader and gap; 'cone_gap' published leader, bumper gap; 'cone_filt' cone plus filters, bumper gap"""
    n=len(E); sp=np.hypot(E[:,6],E[:,7]); h=E[:,5]; ok=V[:,:,8]>0; x,y=V[:,:,0].astype(float),V[:,:,1].astype(float); d=np.hypot(x,y)
    if len(V)==0: d=np.full((1,n),1e9); ok=np.zeros((1,n),bool); x=y=d*0; V=np.zeros((1,n,9))
    f=x*np.cos(h)+y*np.sin(h); lat=-x*np.sin(h)+y*np.cos(h); cos=np.cos(V[:,:,5]-h); ang=np.arctan2(y,x)
    cone=ok&(d>=.5)&(f/np.maximum(d,1e-9)>np.cos(np.deg2rad(5))); filt=(cos>.5)&(np.abs(lat)<1.85)
    M=cone if rule in('old','cone_gap') else cone&filt if rule=='cone_filt' else ok&(f>0)&filt
    Q=np.where(M,d,np.inf); k=Q.argmin(0); has=np.isfinite(Q.min(0)); T=np.arange(n); dd=d[k,T]
    net=dd-half(E[:,3],E[:,4],h-ang[k,T])-half(V[k,T,3],V[k,T,4],V[k,T,5]-ang[k,T])
    gap=dd if rule=='old' else net
    pv=np.r_[False,ok[k[1:],T[:-1]]]&has; nx=np.r_[ok[k[:-1],T[1:]],False]&has; dp=np.r_[0,d[k[1:],T[:-1]]]; dn=np.r_[d[k[:-1],T[1:]],0]
    back=np.where(pv,(dp-dd)/DT,-1.); 
    if rule=='old': back[-1]=-1                                              # published code gives no TTC at the last step
    cent=np.where(pv&nx,(dp-dn)/(2*DT),np.where(pv,(dp-dd)/DT,np.where(nx,(dd-dn)/DT,-1.)))
    tt=lambda c:np.where(has&(gap>0)&(c>.05),gap/np.maximum(c,.05),np.inf)
    tc=tt(back); tl=tc if rule=='old' else tt(cent); hw=np.where(has,np.maximum(gap,0),60.)
    dens=(ok&(d<=35)).sum(0); lo=np.maximum(off[:,laneq],0); r=[]
    for causal in (0,1):
        g=(lambda q,df=0:fc.bdiff(q,DT,defined_from=df)) if causal else (lambda q,df=0:np.gradient(q,DT))
        a=g(sp); j=ema_filter(np.abs(g(a,1)),.4,DT); yr=g(np.unwrap(h)); sv=(fc.trailing_variance if causal else rolling_variance)(yr,10)
        if not causal: acc=bool(np.any(np.abs(a)>10))
        r.append(pack(sp,a,j,sv,lo,tc if causal else tl,hw,dens))
    kk=np.where(has,k,-1)
    return acc,(r[0]@W,tl,r[0][:,6],r[1]@W,tc,r[1][:,6],r[1][:,5],r[1][:,4],kk,np.where(has,cos[k,T],np.nan),np.where(has,lat[k,T],np.nan),np.where(has,dd,np.nan),np.where(has,net,np.nan),V[k,T,3]*has,E[:,3],r[0][:,3]*(r[0][:,0]<.5/28),r[1][:,3]*(r[1][:,0]<.5/28))
WN=['R','ttc','hw','Rc','ttcc','hwc','f6c','f5c','lead','lead_cos','lead_lat','centre_dist','bumper_gap','lead_len','ego_len','st0','st0c']
def wfile(a):
    path,rule,laneq=a; z=np.load(path); z={k:z[k] for k in z.files}; p=v=u=0; out=[]
    for i,(n,m) in enumerate(zip(z['n_steps'],z['n_vehicles'])):
        E=z['ego'][p:p+n]; V=z['veh'][v:v+m*n].reshape(m,n,9); ids=z['veh_id'][u:u+m]
        if E[:,8].sum()<50: out.append((str(z['scenario_id'][i]),'valid_too_short',None))
        else:
            acc,r=scen(E,V,z['lane_offset'][p:p+n],rule,laneq); r=list(r); L=r[8]; r[8]=np.where(L>=0,np.r_[ids,0][L],-1)
            out.append((str(z['scenario_id'][i]),'accel_above_10' if acc else r,{(round(a,2),round(b,2)) for a,b in E[E[:,8]>0,:2]}))
        p+=n; v+=m*n; u+=m
    return out
def waymo(mode,D,N,seed,rule=None,laneq=0):
    P=sorted(glob.glob(D+'/waymo_*.npz')); print('files',len(P)); rng=np.random.default_rng(seed); rule=rule or ('old' if mode=='old' else 'path')
    with mp.get_context('fork').Pool(4) as pool: S=pool.map(wfile,[(p,rule,laneq) for p in P],chunksize=1)
    tag=lambda i:os.path.basename(P[i])[6:-4]; out=[]; ex={}
    if mode=='old': order=list(range(len(P))); rng.shuffle(order); want=[(i,s) for i in order for s in S[i]]
    else:
        seen={}; allk=[]; dup=0
        for i in range(len(P)):
            for s in S[i]:
                hit={}
                for q in (s[2] or ()): 
                    for w in seen.get(q,()): hit[w]=hit.get(w,0)+1
                moving=s[2] is not None and len(s[2])>=10
                if hit and max(hit.values())>=(10 if moving else len(s[2])): dup+=1; continue
                for q in (s[2] or ()): seen.setdefault(q,[]).append(len(allk))
                allk.append((i,s))
        idx=np.arange(len(allk)); rng.shuffle(idx); want=[allk[j] for j in idx]; print('pool',len(allk),'repeated ego driving removed',dup)
    for i,s in want:
        if len(out)>=N: break
        if isinstance(s[1],str): ex[s[1]]=ex.get(s[1],0)+1
        else: out.append((tag(i)+'__'+s[0],s[1]))
    return out,ex,WN
def store(path,out,names):
    tid=np.repeat(np.arange(len(out)),[len(r[0]) for _,r in out]); np.savez(path,tid=tid,ids=np.array([i for i,_ in out]),**{n:np.concatenate([np.asarray(r[j]) for _,r in out]) for j,n in enumerate(names)}); return tid
if __name__=='__main__':
    t0=time.time(); c,mode=sys.argv[1:3]; a=sys.argv[3:]; N=int(a[0]) if a else 5000; seed=int(a[1]) if len(a)>1 else 42; extra=dict(rule=a[2],laneq=int(a[3])) if len(a)>3 else {}
    OUT=WORK+('old_' if mode=='old' else '')+c+(f'_s{seed}' if seed!=42 else '')+(f"_{extra['rule']}_lane{extra['laneq']}" if extra else '')+'.npz'
    out,ex,names=(highd if c=='highd' else waymo)(mode,PACKED,N,seed,**extra); tid=store(OUT,out,names)
    print(c,mode,'tracks',len(out),'excluded',ex,'steps',len(tid),'segments',len(tid)//15000,round(time.time()-t0),'s')
