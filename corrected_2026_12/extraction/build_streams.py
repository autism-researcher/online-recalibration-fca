"""Join the three corpora and write the per-step streams read by ../analysis.

    python build_streams.py            main streams only  -> WORK/streams/main/{compact,compact_causal}/<corpus>_part00.npz, recordings.npz
    python build_streams.py variants   also the sensitivity variants (needs their extraction runs first, see ../README.md)

compact_causal holds what the supervisor may use (past data only); compact holds the separate offline danger labels:
ttc = offline TTC, drac_label = gap / (2 TTC^2) with the unclipped bumper-to-bumper gap that belongs to that TTC.
"""
import numpy as np, os, sys
from config import WORK,weights
W=weights(); w=np.array(W['weights']); b=W['bounds']
inv=lambda x,k:np.clip((b[k]['max']-x)/(b[k]['max']-b[k]['min']),0,1)
fin=lambda t:np.where(np.isfinite(t),inv(np.where(np.isfinite(t),t,1e6),'ttc'),0.)
lof=lambda o:np.clip(o/b['lane_offset']['max'],0,1)
def ngsim(src='ngsim_seed42.npz'):
    z=dict(np.load(WORK+src)); p=np.load(WORK+'ngsim_prep.npz'); LOC=['i-80','lankershim','peachtree','us-101']
    k=np.flatnonzero(np.r_[True,(np.diff(p['rec'])!=0)|(np.diff(p['veh'])!=0)|(np.diff(p['loc'])!=0)]); e=np.r_[k[1:],len(p['rec'])]
    mp={(LOC[l],int(r),int(v)):(s,t) for l,r,v,s,t in zip(p['loc'][k],p['rec'][k],p['veh'][k],k,e)}
    ids=[(s.split('|')[0],int(s.split('|')[1].split('__')[0]),int(s.split('__')[1])) for s in map(str,z['ids'])]; J=np.concatenate([np.arange(*mp[i]) for i in ids])
    assert len(J)==len(z['tid']) and np.abs(p['sh'][J]-z['gap']).max()<1e-9 and np.array_equal(p['lead'][J],z['lead'])
    ok=(z['lead']>0)&(z['gap']>0); net=z['gap']-z['ll']; g=np.where(ok,np.maximum(net,0),60.)
    with np.errstate(all='ignore'): tc=np.where(ok&(net>0)&(z['dv']>.05),g/z['dv'],np.inf)
    tl=p['ttc_label'][J]; h=inv(g,'headway'); f6o=fin(z['ttc']); dl=w[4]*(lof(p['lane_off'][J])-lof(p['lane_old'][J])); f=lambda R,f6,hw,t:R+w[5]*(fin(t)-f6)+w[6]*(h-hw)+dl
    r=dict(st0=z.get('st0',0),st0c=z.get('st0c',0),tid=z['tid'],ids=z['ids'],ttc=tl,ttcc=tc,hw=h,hwc=h,R=f(z['R'],f6o,z['hw'],tl),Rc=f(z['Rc'],z['f6c'],z['hwc'],tc),f6c=fin(tc),lane_offset=p['lane_off'][J],lane_ok=p['lane_ok'][J],bumper_gap=np.where(ok,net,np.nan),frame=p['frame'][J],lead=z['lead'],lead_len=z['ll'],gap_label=p['gap_pos'][J])
    # front-to-front sensitivity: gap = Space_Headway for headway and both TTCs
    gf=np.where(ok,z['gap'],60.); hf=inv(gf,'headway')
    with np.errstate(all='ignore'): tcf=np.where(ok&(z['dv']>.05),gf/z['dv'],np.inf); q=tl/ (p['gap_pos'][J]); tlf=np.where(np.isfinite(tl),q*(p['gap_pos'][J]+p['lead_len'][J]),np.inf)
    fr=dict(r,ttc=tlf,ttcc=tcf,hw=hf,hwc=hf,f6c=fin(tcf)); fr['R']=r['R']+w[5]*(fin(tlf)-fin(tl))+w[6]*(hf-h); fr['Rc']=r['Rc']+w[5]*(fin(tcf)-fin(tc))+w[6]*(hf-h)
    # causal filtered positions for the supervisor's closing speed
    cc=p['close_causal'][J]
    with np.errstate(all='ignore'): tq=np.where(ok&(net>0)&(cc>.05),g/cc,np.inf)
    cf=dict(r,ttcc=tq,f6c=fin(tq),Rc=r['Rc']+w[5]*(fin(tq)-fin(tc)))
    r['rec']=np.array([f'{i[0]}|{i[1]}' for i in ids])
    for nme in np.unique([i[0] for i in ids]): q=np.array([i[0] for i in ids])[z['tid']]==nme; print('NGSIM',nme,'steps',q.sum(),'offset undefined %.3f'%(~r['lane_ok'][q]).mean(),'offset saturated %.3f'%(r['lane_offset'][q]>=1.5).mean())
    return r,fr,cf
def put(name,parts,label='own'):
    """label own: separate offline TTC; shared: the supervisor's own TTC"""
    for d in('compact','compact_causal'):
        D=WORK+f'streams/{name}/{d}'; os.makedirs(D,exist_ok=True)
        for c,z in parts.items():
            s='c' if d=='compact_causal' or label=='shared' else ''; R=z['Rc' if d=='compact_causal' else 'R']
            x={}
            if name=='main' and d=='compact':
                t,g=z['ttc'],z['gap_label']
                with np.errstate(all='ignore'): x['drac_label']=np.where(np.isfinite(t)&(t>0)&(g>0),g/(2*t**2),0.)
            np.savez(f'{D}/{c}_part00.npz',R=R,ttc=z['ttc'+s],hw=z['hw'+s],tid=z['tid'].astype(np.int32),**x)
def summary(name,parts):
    for c,z in parts.items():
        n=len(z['tid']); print(f"{name:12s} {c:6s} tracks {z['tid'][-1]+1} steps {n} segments {n//15000} R range {z['Rc'].min():.3f}-{z['Rc'].max():.3f} finite {np.isfinite(z['Rc']).all() and np.isfinite(z['R']).all()} label<1.5 {(z['ttc']<1.5).sum()} supervisor TTC<1.5 {(z['ttcc']<1.5).sum()} both {((z['ttc']<1.5)&(z['ttcc']<1.5)).sum()}")
def recs(name,parts,ng=None): np.savez(WORK+f'streams/{name}/recordings.npz',**{c:(ng if c=='ngsim' and ng is not None else z['rec']) for c,z in parts.items()})
def ld(f):
    z=dict(np.load(WORK+f)); z['rec']=np.array([i.split('__')[0] for i in z['ids']]); return z
if __name__=='__main__':
    n,nf,nc=ngsim(); h=ld('highd.npz'); wy=ld('waymo.npz'); base=dict(highd=h,ngsim=n,waymo=wy)
    h['gap_label']=60-58*h['hw'].astype(float); wy['gap_label']=wy['bumper_gap'].astype(float)   # highD: no danger step reaches the 2 m floor of the feature
    V=dict(main=(base,'own'))
    if sys.argv[1:]==['variants']:
        V.update(shared=(base,'shared'),front=(dict(base,ngsim=nf),'own'),causalclose=(dict(base,ngsim=nc),'own'))
        for k,f in dict(oldlead='waymo_cone_gap_lane0',conefilt='waymo_cone_filt_lane0',seglane='waymo_path_lane3').items(): V['way_'+k]=(dict(base,waymo=ld(f+'.npz')),'own')
        V['nottc']=({c:dict(z,Rc=z['Rc']-w[5]*z['f6c'],R=z['R']-w[5]*fin(z['ttc'])) for c,z in base.items()},'own')
        V['steer0']=({c:dict(z,Rc=z['Rc']-w[3]*z['st0c'],R=z['R']-w[3]*z['st0']) for c,z in base.items()},'own')
        fw=np.array([r.split('|')[0] in('us-101','i-80') for r in n['rec']]); q=fw[n['tid']]; nn={k:n[k][q] for k in('R','Rc','ttc','ttcc','hw','hwc')}; nn['tid']=(np.cumsum(fw)-1)[n['tid'][q]]; nn['rec']=n['rec'][fw]; V['freeway']=(dict(base,ngsim=nn),'own')
        for sd in(1,2): V[f'seed{sd}']=(dict(highd=ld(f'highd_s{sd}.npz'),ngsim=ngsim(f'ngsim_seed{sd}.npz')[0],waymo=ld(f'waymo_s{sd}.npz')),'own')
    for k,(p,l) in V.items(): put(k,p,l); recs(k,p,V[k][0]['ngsim'].get('rec',n['rec'])); summary(k,p)
