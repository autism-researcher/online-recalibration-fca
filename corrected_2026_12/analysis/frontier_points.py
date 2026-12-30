"""Points of the frontier figure (Fig. 4) that final_pipeline.py does not compute.

    python frontier_points.py STREAMS OUT_DIR      (writes frontier_points.json)

Each value is [rate deviation, mean-max under-protection vs trailing reference, vs centered reference], averaged over segments.
"""
from baselines import *
def pt(j):
    c,i,s=SG[j];S=d[c]['R'][s];q=lambda t:np.quantile(S[:WIN],1-t);b=fp.cusum(S,q(.1),.1,WIN,6.,.25)
    A=dict(small_step_138=onl(S,q(.138),.002,.138),level_ACI=realaci(S,NS,.005,.1),const_heldout=CT[c][s],cp_k025=b[0] if isinstance(b,tuple) else b)
    Bt=winq(S,WIN,.9,1,10,WIN);Bc=fp.centered_B(S,WIN,.1)
    return [[*fp.calib(S,v,Bt,WARM,WIN,.1)[:2],fp.calib(S,v,Bc,WARM,WIN,.1)[1]] for v in A.values()],list(A)
if __name__=='__main__':
    with Pool(4) as p: r=p.map(pt,range(len(SG)),chunksize=8)
    o=dict(zip(r[0][1],np.mean([x[0] for x in r],0).tolist())); print(o); json.dump(o,open(OUT+'frontier_points.json','w'),indent=1)
