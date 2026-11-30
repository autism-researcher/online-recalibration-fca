import sys, pandas as pd, numpy as np
f=sys.argv[1]
t=pd.read_csv(f+'_ticks.csv'); s=pd.read_csv(f+'_summary.csv').set_index(['arm','seed'])
out=[]
for (arm,seed),g in t[t.arm.isin(['fixed','clamp','online'])].groupby(['arm','seed']):
    if s.loc[(arm,seed),'status']!='ok': continue
    reached=not np.isnan(s.loc[(arm,seed),'onset_t'])
    g=g[g.t>=-2.0].reset_index(drop=True)
    calm=g[g.t< -1.75]                      # first 5 supervised ticks
    fi=g.index[g.fire==1]
    ff=g.t[fi[0]] if len(fi) else np.nan
    Bff=g.B_eff[fi[0]] if len(fi) else np.nan
    Rff=g.risk[fi[0]] if len(fi) else np.nan
    br=g[g.brake>0.5]; mov=g[g.speed>=0.5]
    onsets=((g.fire.diff()==1)).sum()
    restarts=((g.speed<0.5)&(g.throttle>0.5)).sum()
    out.append(dict(arm=arm,seed=seed,reached=reached,calmR=calm.risk.mean(),B0=g.B_eff[0],
       first_fire=ff,B_at_ff=Bff,R_at_ff=Rff,
       Rbrake_med=br.risk.median() if len(br) else np.nan,
       Bbrake_med=br.B_eff.median() if len(br) else np.nan,
       frac_R_above_B_braking=(br.risk>br.B_eff).mean() if len(br) else np.nan,
       frac_stand=(g.speed<0.5).mean(),onsets=onsets,
       R_restart_med=g[(g.speed<0.5)&(g.throttle>0.5)].risk.median()))
r=pd.DataFrame(out)
r.to_csv('/home/claude/lockup_'+f.split('/')[-1]+'.csv',index=False)
pd.set_option('display.width',250)
print(r.groupby(['arm','reached']).agg(n=('seed','size'),calmR=('calmR','median'),B0=('B0','median'),ff=('first_fire','median'),
   Bff=('B_at_ff','median'),Rbr=('Rbrake_med','median'),Bbr=('Bbrake_med','median'),
   stand=('frac_stand','mean'),onsets=('onsets','median'),Rrest=('R_restart_med','median')).round(3).to_string())
