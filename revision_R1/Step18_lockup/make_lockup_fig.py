"""Lock-up diagnostic figure: CARLA cut-in, full risk score, seed 0, replicate A (frozen Step 13 logs)."""
import sys, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
D=sys.argv[1]
t=pd.read_csv(D+'/full_cut_A_ticks.csv'); s=pd.read_csv(D+'/full_cut_A_summary.csv')
seed=0; trig=s[(s.arm=='none')&(s.seed==seed)].cut_trigger_t.iloc[0]
arms=[('fixed','fixed boundary','0.55','-'),('online','online ACI','0.0','--'),('clamp','clamp','0.0','-')]
plt.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(4,1,figsize=(6.6,6.4),sharex=True,gridspec_kw={'height_ratios':[1.1,1,1,1]})
for a,lab,c,ls in arms:
    g=t[(t.arm==a)&(t.seed==seed)]
    ax[0].plot(g.t,g.speed,color=c,ls=ls,lw=1.2 if a!='clamp' else 1.6,label=lab)
ax[0].set_ylabel('ego speed (m/s)'); ax[0].legend(frameon=False,ncol=1,loc='center left',bbox_to_anchor=(0.12,0.45))
ax[0].set_title('(A) Ego speed',loc='left',fontsize=8)
for k,(a,lab,c,ls) in enumerate(arms):
    g=t[(t.arm==a)&(t.seed==seed)]; A=ax[k+1]
    A.plot(g.t,g.risk,color='0.6',lw=0.8,label='risk score $R_t$')
    A.plot(g.t,g.B_eff,color='0.0',lw=1.4,label='enforced boundary')
    for _,r in g[g.brake>0.5].iterrows(): pass
    A.fill_between(g.t,0,1,where=g.brake>0.5,transform=A.get_xaxis_transform(),color='0.85',lw=0,label='full brake')
    A.set_ylim(0,0.30 if a!='online' else 0.45); A.set_ylabel('score')
    A.set_title('(%s) %s'%('BCD'[k],lab),loc='left',fontsize=8)
ax[1].legend(frameon=False,ncol=3,loc='upper left')
for A in ax:
    A.axvline(-2.0,color='0.3',lw=0.6,ls=':'); A.axvline(trig,color='0.3',lw=0.6,ls='-.')
ax[0].text(-1.9,15.2,'supervisor on',fontsize=7,va='bottom'); ax[0].text(trig+0.1,15.2,'cut-in trigger (unsupervised run)',fontsize=7,va='bottom'); ax[0].set_ylim(-0.5,17)
ax[-1].set_xlabel('time (s)'); ax[-1].set_xlim(-2.5,20)
fig.tight_layout(); fig.savefig('Paper4_CARLA_Lockup.png',dpi=300); print('trigger',trig)
