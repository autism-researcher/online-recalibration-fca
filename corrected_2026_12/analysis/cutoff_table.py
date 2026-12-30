"""Table of the NGSIM low-pass cutoff sweep.   python cutoff_table.py WORK_DIR

Reads cutoff_raw.npz, cutoff_1.npz, cutoff_2.npz, cutoff_4.npz (extraction/ngsim_cutoff_sweep.py)."""
import sys
from rules import *
from winq import winq
from final_pipeline import centered_B,calib
if __name__=='__main__':
    for c in('raw','1','2','4'):
        R=np.load(os.path.join(sys.argv[1],f'cutoff_{c}.npz'))['R']; r=[]
        for i in range(len(R)//SEG):
            S=R[i*SEG:(i+1)*SEG]; b0=np.quantile(S[:WIN],.9); u=winq(S,NS,.9,0,1,50); u[:50]=np.quantile(S[:50],.9)
            T=winq(S,WIN,.9,1,10,WIN); C=centered_B(S,WIN,.1); x=[]
            for b in(onl(S,b0,.05,.1),clp(S,u,b0,.05,.1,.02)): x+=[*calib(S,b,T,WARM,WIN,.1)[:2],calib(S,b,C,WARM,WIN,.1)[1]]
            r.append(x)
        m=np.mean(r,0); print(c,'segments',len(r),'| online ACI dev %.4f UP trailing %.3f centered %.3f | clamp dev %.4f UP trailing %.3f centered %.3f'%tuple(m))
