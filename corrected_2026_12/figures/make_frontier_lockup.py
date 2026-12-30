"""Fig. 4 (frontier) and Fig. 6 (one CARLA cut-in seed).

    python make_frontier_lockup.py RESULTS_DIR OUT_DIR [CARLA_LOG_DIR]

RESULTS_DIR needs final.json, s01.json and frontier_points.json. Fig. 6 needs the per-tick log full_cut_A_ticks.csv, which is
too large for the repository and is available from the corresponding author on request; it is skipped without CARLA_LOG_DIR."""
import sys,os
import json,numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D; from matplotlib.patches import Patch
V,O=(os.path.join(x,'') for x in sys.argv[1:3]); os.makedirs(O,exist_ok=True)
rows=json.load(open(V+'final.json'))['segments']; s1=json.load(open(V+'s01.json'))['results']; ce=json.load(open(V+'frontier_points.json')); cp=ce['cp_k025']
plt.rcParams.update({'font.size':9,'savefig.dpi':300,'axes.spines.top':False,'axes.spines.right':False})
GE,GF,BE,BF='#B8860B','#DAA520','#2166AC','#4A90D9'
P=[('fixed boundary','fixed','s','#999999','#555555'),('periodic batch','batch','s','white','#555555'),('change-point batch, $k$=0.5','cp_batch','D','white','#555555'),
('change-point batch, $k$=0.25',(cp[0],cp[1],cp[2]),'D','#555555','#222222'),('DtACI (adapted)','dtaci','^','#E07B39','#A04A10'),('SAOCP-style (adapted)','saocp','v','#E07B39','#A04A10'),
('decaying step, $\\eta_0$=0.05','decay_0.05','P','#5FA64A','#2F6B20'),('decaying step, $\\eta_0$=0.5','decay_0.5','X','#5FA64A','#2F6B20'),
('small step at the clamp\'s rate',ce['small_step_138'][:3],'o','white','#B8860B'),
('level-based ACI',ce['level_ACI'][:3],'h','#F2C6DE','#A0307A'),('$U_t$ alone','U_alone','*','#7D4FA5','#4B2A70'),('constant, other recordings',ce['const_heldout'][:3],'p','#C44E52','#7A1F22')]
fig,ax=plt.subplots(1,2,figsize=(10.5,4.2),sharey=True)
for j,(A,key,s,t) in enumerate(((ax[0],'cal_trail','meanmax_up_trailing','(A) Trailing reference (causal, primary)'),(ax[1],'cal','meanmax_up_centered','(B) Centered reference (retrospective)'))):
    m=lambda a,i:np.mean([r[key][a][i] for r in rows])
    g=sorted(s1,key=float); x=[s1[k]['online']['rate_dev'] for k in g]; y=[s1[k]['online'][s] for k in g]
    A.plot(x,y,'-o',color=GF,mec=GE,ms=6,label='online ACI, $\\gamma$ = 0.002 ... 0.2')
    for k,a,b in zip(g,x,y):
        if k in('0.002','0.05','0.2'): A.annotate(f'$\\gamma$={k}',(a,b),xytext=(6,5) if k!='0.002' or j else (-46,-9),textcoords='offset points',fontsize=8,color='#7A5A00')
    M=['clamp_m0.0','clamp_m0.01','clamp_m0.02','clamp_m0.04']; A.plot([m(a,0) for a in M],[m(a,1) for a in M],'-o',color=BF,mec=BE,ms=6,label='clamp, $\\gamma$ = 0.05, $m$ = 0 ... 0.04',zorder=4)
    for lab,a,mk,fc,ec in P:
        q=(m(a,0),m(a,1)) if isinstance(a,str) else (a[0],a[1+j]); A.scatter(*q,marker=mk,s=75,color=fc,edgecolor=ec,lw=1.2,label=lab,zorder=3)
    A.set_xscale('log'); A.set_ylim(0.05,.5); A.set_title(t,fontsize=10); A.grid(color='.92'); A.set_axisbelow(True); A.set_xlabel('rate deviation from target $\\tau$ (log scale)')
ax[0].set_ylabel('mean segment-wise maximum\nunder-protection (lower = better)')
h,l=ax[0].get_legend_handles_labels(); fig.tight_layout(rect=(0,.21,1,1)); fig.legend(h,l,ncol=4,loc='lower center',frameon=False,fontsize=8.5); fig.savefig(O+'Paper4_SafetyRate_Frontier.png',bbox_inches='tight'); plt.close(fig)
if len(sys.argv)<4: sys.exit(0)
D=os.path.join(sys.argv[3],'')
t=pd.read_csv(D+'full_cut_A_ticks.csv'); s=pd.read_csv(D+'full_cut_A_summary.csv'); trig=s[(s.arm=='none')&(s.seed==0)].cut_trigger_t.iloc[0]
fig,ax=plt.subplots(4,1,figsize=(6.2,6.6),sharex=True)
for a,lab,c,ls,lw in(('fixed','Fixed boundary','.55','-',1.3),('online','Online ACI','0','--',1.4),('clamp','Clamp','0','-',2)):
    g=t[(t.arm==a)&(t.seed==0)]; ax[0].plot(g.t,g.speed,color=c,ls=ls,lw=lw)
ax[0].set_ylim(-.5,17); ax[0].set_ylabel('ego speed (m/s)'); ax[0].set_title('(A) Ego speed of the three supervised runs',loc='left',fontsize=9.5)
for k,(a,lab) in enumerate((('fixed','Fixed boundary'),('online','Online ACI'),('clamp','Clamp'))):
    g=t[(t.arm==a)&(t.seed==0)]; A=ax[k+1]; A.fill_between(g.t,0,1,where=g.brake>.5,transform=A.get_xaxis_transform(),color='.85',lw=0); A.plot(g.t,g.risk,color='.6',lw=.9); A.plot(g.t,g.B_eff,color='0',lw=1.6)
    A.set_ylim(0,.45 if a=='online' else .3); A.set_ylabel('score'); A.set_title(f'({"BCD"[k]}) {lab}: risk score and boundary',loc='left',fontsize=9.5)
for A in ax: A.axvline(-2,color='.3',lw=.8,ls=':'); A.axvline(trig,color='.3',lw=.8,ls='-.')
ax[0].text(-1.9,15.3,'supervisors on',fontsize=8); ax[0].text(trig+.1,15.3,'cut-in trigger (unsupervised run)',fontsize=8); ax[3].set_xlabel('time (s)'); ax[3].set_xlim(-2.5,20)
fig.tight_layout(rect=(0,0,1,.9)); L=lambda **k:Line2D([],[],**k); x0=ax[0].get_position().x0
a=fig.legend([L(color='.55',lw=1.3),L(color='0',ls='--'),L(color='0',lw=2)],['Fixed boundary','Online ACI','Clamp'],ncol=3,title='Panel A (ego speed):',alignment='left',loc='lower left',bbox_to_anchor=(x0,.945),frameon=False,fontsize=8.5,title_fontsize=8.5)
fig.legend([L(color='.6'),L(color='0',lw=1.6),Patch(color='.85')],['risk score $R_t$','enforced boundary $B^{\\mathrm{eff}}_t$','full brake'],ncol=3,title='Panels B, C and D (one supervisor each):',alignment='left',loc='lower left',bbox_to_anchor=(x0,.893),frameon=False,fontsize=8.5,title_fontsize=8.5)
fig.savefig(O+'Paper4_CARLA_Lockup.png',bbox_inches='tight')
