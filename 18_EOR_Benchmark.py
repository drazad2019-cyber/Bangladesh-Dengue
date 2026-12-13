"""Post-hoc EOR comparison on frozen FARE-Dengue predictions. No fitting.
Rastogi & Joachims (2024), Algorithm 1, DOI 10.1145/3689904.3694703.
Run: python 18_EOR_Benchmark.py --root E:/Dengue
"""
import argparse, hashlib, itertools
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss

CAPS = [5,10,15,20,30,40,50,60]
SETS = {'Narrow':[.8,1,1.25], 'Moderate':[2/3,1,1.5], 'Wide':[.5,1,2]}

def read_predictions(path):
    d = pd.read_csv(path)
    cols = ['synthetic_id','residence','severe_dengue','predicted_risk']
    if not set(cols).issubset(d): raise ValueError(f'{path}: required columns: {cols}')
    d = d[cols].copy()
    if d.isna().any().any() or d.synthetic_id.duplicated().any(): raise ValueError('Missing values or duplicate IDs')
    if set(d.residence) != {'Urban','Rural'} or not set(d.severe_dengue).issubset({0,1}): raise ValueError('Invalid groups or labels')
    p = d.predicted_risk.to_numpy(float)
    if not np.all(np.isfinite(p)&(p>0)&(p<1)): raise ValueError('Invalid risk probabilities')
    return d

def prefix(x): return np.r_[0., np.cumsum(x)]
def shift(p,m): return m*p/(1-p+m*p)

def eor_prefixes(u,r):
    # Greedily append the group head that minimises absolute nominal coverage gap.
    # Deterministic tie: Urban first; within-group equal risks are sorted by ID.
    U,R=prefix(u),prefix(r); a=b=0; q=[0]
    for _ in range(len(u)+len(r)):
        gu=abs(U[a+1]/U[-1]-R[b]/R[-1]) if a<len(u) else np.inf
        gr=abs(U[a]/U[-1]-R[b+1]/R[-1]) if b<len(r) else np.inf
        if gu<=gr: a+=1
        else: b+=1
        q.append(a)
    return np.asarray(q)

def analyse(d, cohort):
    u=d[d.residence=='Urban'].sort_values(['predicted_risk','synthetic_id'],ascending=[False,True]); r=d[d.residence=='Rural'].sort_values(['predicted_risk','synthetic_id'],ascending=[False,True]);
    pu,pr=u.predicted_risk.to_numpy(),r.predicted_risk.to_numpy(); U,R=prefix(pu),prefix(pr)
    Yu,Yr=prefix(u.severe_dengue.to_numpy()),prefix(r.severe_dengue.to_numpy()); assert Yu[-1]>0 and Yr[-1]>0
    eor=eor_prefixes(pu,pr); n=len(d); rows=[]; scenarios=[]
    for cap in CAPS:
        k=n*cap//100; q=np.arange(max(0,k-len(r)),min(k,len(u))+1); z=k-q
        nominal=100*abs(U[q]/U[-1]-R[z]/R[-1]); D=U[q]+R[z]
        # stable tie-breaking: higher nominal detection then smaller urban quota
        nominal_min=q[np.lexsort((q,-D,nominal))[0]]
        global_q=q[np.lexsort((q,-D))[0]]
        for name, mults in SETS.items():
            pairs=list(itertools.product(mults,repeat=2)); losses=[]; gaps=[]
            for mu,mr in pairs:
                A,B=prefix(shift(pu,mu)),prefix(shift(pr,mr)); Ds=A[q]+B[z]
                losses.append(100*(Ds.max()-Ds)/Ds.max()); gaps.append(100*abs(A[q]/A[-1]-B[z]/B[-1]))
            losses=np.array(losses); gaps=np.array(gaps); L=losses.max(axis=0); G=gaps.max(axis=0)
            minloss=np.lexsort((q,G,L))[0]; mingap=np.lexsort((q,L,G))[0]
            eligible=np.flatnonzero(G<=5.)
            fare=eligible[np.lexsort((q[eligible],G[eligible],L[eligible]))[0]] if len(eligible) else mingap
            policies={'Global risk':global_q,'Proportional risk':k*len(u)//n,'EOR (greedy)':eor[k],'Nominal minimum gap':nominal_min,'Minimax loss':q[minloss],'Minimax gap':q[mingap],'FARE-Dengue':q[fare]}
            for policy,a in policies.items():
                a=int(a); b=k-a; j=a-q[0]; assert q[j]==a and a+b==k
                du,dr=Yu[a],Yr[b]; su,sr=100*du/Yu[-1],100*dr/Yr[-1]; det=du+dr
                rows.append(dict(cohort=cohort,capacity_pct=cap,uncertainty=name,policy=policy,slots=k,urban_slots=a,rural_slots=b,urban_severe=int(Yu[-1]),rural_severe=int(Yr[-1]),urban_detected=int(du),rural_detected=int(dr),detected=int(det),missed=int(Yu[-1]+Yr[-1]-det),sensitivity_pct=100*det/(Yu[-1]+Yr[-1]),PPV_pct=100*det/k,urban_sensitivity_pct=su,rural_sensitivity_pct=sr,observed_gap_pp=abs(su-sr),nominal_gap_pp=nominal[j],worst_loss_pct=L[j],worst_gap_pp=G[j],model_target_attained=bool(G[j]<=5),observed_target_attained=bool(abs(su-sr)<=5),fare_target_feasible=bool(len(eligible)),fare_fallback=bool(policy=='FARE-Dengue' and not len(eligible))))
                for i,(mu,mr) in enumerate(pairs):
                    scenarios.append(dict(cohort=cohort,capacity_pct=cap,uncertainty=name,policy=policy,urban_multiplier=mu,rural_multiplier=mr,loss_pct=losses[i,j],gap_pp=gaps[i,j]))
    return pd.DataFrame(rows),pd.DataFrame(scenarios)

def find(root,name):
    matches=sorted(root.rglob(name));
    if len(matches)>1: raise ValueError(f'Multiple {name} files found: {matches}; specify path explicitly.')
    return matches[0] if matches else None

def main():
    a=argparse.ArgumentParser(); a.add_argument('--root',type=Path,default=Path.cwd()); a.add_argument('--test',type=Path); a.add_argument('--validation',type=Path); args=a.parse_args()
    test=args.test or find(args.root,'12_Test_Risk_Predictions.csv'); val=args.validation or find(args.root,'06_Validation_Risk_Predictions.csv')
    if test is None: raise SystemExit('Frozen 12_Test_Risk_Predictions.csv not found. Supply --test PATH. No model will be fitted.')
    out=args.root/'18_EOR_Results'; out.mkdir(parents=True,exist_ok=True); allrows=[]; allsc=[]; audit=[]
    for label,path in [('Test',test),('Validation',val)]:
        if path is None: continue
        d=read_predictions(path); y=d.severe_dengue; p=d.predicted_risk
        if len(d)!=20000 or y.sum()!=1198: raise ValueError(f'{label} cohort size/severe labels differ from frozen protocol')
        auc=roc_auc_score(y,p); ap=average_precision_score(y,p); brier=brier_score_loss(y,p)
        expected=(.760449,.204175,.052186) if label=='Test' else (.75807,.19698,.05242)
        if not np.allclose([auc,ap,brier],expected,atol=1e-5,rtol=0): raise ValueError(f'{label}: model metrics do not match published frozen results: {auc,ap,brier}')
        rows,sc=analyse(d,label); primary=rows[(rows.capacity_pct==20)&(rows.uncertainty=='Moderate')]; f=primary[primary.policy=='FARE-Dengue'].iloc[0]; g=primary[primary.policy=='Global risk'].iloc[0]
        if label=='Test':
            if (f.detected,g.detected)!=(648,643) or not np.allclose([f.worst_loss_pct,f.worst_gap_pp,g.worst_loss_pct,g.worst_gap_pp],[6.6315,4.9801,4.7263,10.4707],atol=.00015,rtol=0): raise ValueError('Frozen FARE/global primary results did not reproduce. Investigate before using EOR outputs.\n'+primary.to_string(index=False))
        allrows.append(rows);allsc.append(sc);audit.append(dict(cohort=label,input_file=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),n=len(d),severe=int(y.sum()),auc=auc,ap=ap,brier=brier))
    results=pd.concat(allrows,ignore_index=True); results.to_csv(out/'18_EOR_All_Capacities.csv',index=False); pd.concat(allsc,ignore_index=True).to_csv(out/'18_EOR_Scenario_Metrics.csv',index=False); pd.DataFrame(audit).to_csv(out/'18_EOR_Input_Audit.csv',index=False)
    main=results[(results.cohort=='Test')&(results.capacity_pct==20)&(results.uncertainty=='Moderate')]; main.to_csv(out/'18_EOR_Primary_Comparison.csv',index=False)
    print('Frozen input and primary FARE/global reproduction checks passed. No retraining.'); print(main[['policy','detected','missed','sensitivity_pct','PPV_pct','urban_sensitivity_pct','rural_sensitivity_pct','observed_gap_pp','nominal_gap_pp','worst_loss_pct','worst_gap_pp']].round(4).to_string(index=False)); print(f'Outputs: {out}')

if __name__=='__main__': main()
