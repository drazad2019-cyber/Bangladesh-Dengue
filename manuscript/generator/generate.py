import numpy as np
import csv
from pathlib import Path
p=Path(__file__).parent
N=100000
r=np.random.default_rng(20261128)
def sig(x): return 1/(1+np.exp(-x))
def b(x): return r.binomial(1,np.broadcast_to(x,(N,)))
def norm(m,s,lo,hi,d=1): return np.round(np.clip(r.normal(m,s,N),lo,hi),d)
def logn(m,s,lo,hi): return np.round(np.clip(r.lognormal(np.log(m),s,N),lo,hi),1)
D={}; meta=[]
def add(k,v,desc,unit='0=No; 1=Yes',stage='Presentation'):
 D[k]=v; meta.append((k,desc,unit,stage))
add('synthetic_id',[f'SYN-BD-{i:06d}' for i in range(1,N+1)],'Artificial encounter identifier','Text','Identifier')
add('data_origin',['SYNTHETIC']*N,'All records simulated','SYNTHETIC','Identifier')
a=np.clip(np.round(r.normal(36,19,N)),1,95).astype(int); male=b(.58); rural=b(.40)
add('age_years',a,'Age','years'); add('sex',np.where(male,'Male','Female'),'Simulated sex','Male/Female')
add('division',r.choice(['Dhaka','Chattogram','Rajshahi','Khulna','Barishal','Sylhet','Rangpur','Mymensingh'],N,p=[.43,.20,.09,.08,.06,.05,.05,.04]),'Residence division; assumed weights','Category')
add('residence',np.where(rural,'Rural','Urban'),'Residence type','Category')
add('scenario_month',r.choice(np.arange(1,13),N,p=[.01,.01,.01,.02,.04,.07,.13,.20,.22,.17,.09,.03]),'Hypothetical seasonal month, no actual year','1–12')
for k,prob in [('diabetes',sig(-4+.055*a)),('hypertension',sig(-4.3+.065*a)),('chronic_kidney_disease',sig(-6+.055*a)),('previous_dengue',.19)]: add(k,b(prob),k.replace('_',' '))
day=np.clip(r.poisson(3.1+.7*rural,N)+1,1,12); add('illness_day_at_presentation',day,'Days from symptom onset, day 1 = onset','days')
z=r.normal(0,1,N)+.20*(day-4)+.45*D['diabetes']+.55*D['chronic_kidney_disease']+.40*(a>=65)+.25*(a<=12)+.35*D['previous_dengue']
for k,inter,slope in [('fever',3,.15),('headache',.6,.2),('myalgia',.8,.25),('rash',-1,.2),('abdominal_pain',-1.3,.65),('persistent_vomiting',-1.8,.75),('mucosal_bleeding',-2.7,.8),('lethargy_or_restlessness',-2,.7),('clinical_fluid_accumulation',-3,.9),('liver_enlargement_gt2cm',-3,.6)]: add(k,b(sig(inter+slope*z)),k.replace('_',' '))
add('temperature_c',norm(37.7+.5*D['fever'],.6,35,41),'Temperature','°C')
add('heart_rate_bpm',norm(87+5*z+12*(a<12),12,45,180,0),'Heart rate','beats/min')
sbp=norm(117-4*z-12*(a<12),12,65,190,0); dbp=np.minimum(norm(74-1.5*z-7*(a<12),9,35,115,0),sbp-10)
add('sbp_mmhg',sbp,'Systolic blood pressure','mmHg'); add('dbp_mmhg',dbp,'Diastolic blood pressure','mmHg')
plate=logn(125*np.exp(-.32*z),.43,8,450); add('platelets_10e9_l',plate,'Initial platelet count','10^9/L')
add('wbc_10e9_l',logn(4.3*np.exp(-.1*z),.35,1,18),'Initial white cell count','10^9/L')
hb=norm(12.4+1.3*male+.25*z,1.35,6,19); add('haemoglobin_g_dl',hb,'Initial haemoglobin','g/dL'); add('haematocrit_pct',norm(3*hb+.8*z,2,18,60),'Initial haematocrit','%')
add('alt_u_l',logn(46*np.exp(.37*z),.6,8,900),'Initial ALT','U/L'); add('ast_u_l',logn(62*np.exp(.38*z),.65,10,950),'Initial AST','U/L')
add('creatinine_mg_dl',logn((.8+.65*D['chronic_kidney_disease'])*np.exp(.12*z),.25,.25,8),'Initial creatinine','mg/dL')
add('albumin_g_dl',norm(4-.15*z,.4,1.8,5.5),'Initial albumin','g/dL')
add('warning_sign_at_presentation',np.maximum.reduce([D[k] for k in ['abdominal_pain','persistent_vomiting','mucosal_bleeding','lethargy_or_restlessness','clinical_fluid_accumulation','liver_enlargement_gt2cm']]),'Any of six captured WHO warning signs; serial haematocrit/platelet criterion not assessed')
# Outcomes arise from assumed latent risk, not from fitted patient data.
shock=b(sig(-4.7+1.15*z)); resp=b(sig(-5.3+z)); bleed=b(sig(-5.1+.9*z)); organ=b(sig(-5.2+z)); severe=np.maximum.reduce([shock,resp,bleed,organ]); admit=np.maximum(severe,b(sig(-1.5+.65*z+1.1*D['warning_sign_at_presentation']))); icu=severe*b(sig(-1.2+.55*z)); death=severe*b(sig(-4.5+.65*z+.65*(a>=65)))
for k,v in [('shock_due_to_plasma_leakage',shock),('respiratory_distress_due_to_fluid',resp),('severe_bleeding',bleed),('severe_organ_impairment',organ),('severe_dengue',severe),('hospitalised',admit),('icu_admission',icu),('in_hospital_death',death)]: add(k,v,k.replace('_',' '),stage='Follow-up outcome')
add('dengue_classification',np.where(severe,'Severe',np.where(D['warning_sign_at_presentation'],'With warning signs','Without captured warning signs')),'WHO-inspired classification using captured signs only','Category','Derived outcome')
los=np.where(admit,np.clip(r.poisson(3+2*severe+2*icu,N)+1,1,30),0); add('length_of_stay_days',los,'Hospital stay; zero for non-admitted','days','Follow-up outcome')
assert len(set(D['synthetic_id']))==N and np.all(icu<=admit) and np.all(death<=admit) and np.all(severe<=admit) and np.all(sbp>dbp)
with open(p/'SYNTHETIC_Bangladesh_Dengue_100000.csv','w',newline='') as f:
 w=csv.writer(f); w.writerow(D); w.writerows(zip(*D.values()))
with open(p/'data_dictionary.csv','w',newline='') as f:
 w=csv.writer(f); w.writerow(['variable','description','unit_or_coding','timing']); w.writerows(meta)
with open(p/'quality_summary.csv','w',newline='') as f:
 w=csv.writer(f); w.writerow(['metric','value']); w.writerows([('records',N),('variables',len(D)),('missing_cells',0),('unique_ids',N)]+[(k,int(D[k].sum())) for k in ['severe_dengue','hospitalised','icu_admission','in_hospital_death','warning_sign_at_presentation']])
print(N,len(D),[(k,int(D[k].sum())) for k in ['severe_dengue','hospitalised','icu_admission','in_hospital_death']])
