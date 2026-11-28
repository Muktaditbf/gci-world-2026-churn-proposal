import pandas as pd, numpy as np, json, sys; sys.path.insert(0,"analysis")
from features import build
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier
raw=pd.read_parquet("data/merged.parquet")
X,y=build(raw)
# --- leakage gate: shuffled labels
rng=np.random.default_rng(0); ysh=pd.Series(rng.permutation(y.values))
m=XGBClassifier(n_estimators=150,learning_rate=.05,max_depth=5,eval_metric="auc",n_jobs=12,tree_method="hist")
p=cross_val_predict(m,X,ysh,cv=StratifiedKFold(3,shuffle=True,random_state=0),method="predict_proba")[:,1]
print("SHUFFLED-LABEL AUC %.4f  (must be ~0.50)"%roc_auc_score(ysh,p))

p=np.load("data/oof_xgb.npy")
d=pd.DataFrame({"p":p,"y":y.values,"rev":raw.rev_Mean.fillna(raw.rev_Mean.median()).values,
  "months":raw.months.values,"eqp":raw.eqpdays.values})
d["tier"]=pd.cut(d.p,[0,.40,.60,.75,1.01],labels=["Low","Watch","High","Critical"])
N=len(d); ARPU=d.rev.mean()
t=d.groupby("tier",observed=True).agg(n=("y","size"),rate=("y","mean"),arpu=("rev","mean"))
t["rev_at_risk"]=t.n*t.rate*t.arpu*12
print(t.round(1).to_string())
print("total rev at risk $%.1fM"%(t.rev_at_risk.sum()/1e6))

def campaign(share,save,cost):
    k=int(N*share); s=d.nlargest(k,"p")
    ch=s.y.sum(); saved=ch*save; gross=saved*s.rev.mean()*12; spend=k*cost
    return dict(contacts=k,churners=int(ch),saved=int(round(saved)),gross=round(gross),
                spend=round(spend),net=round(gross-spend),roi=round(gross/spend-1,2))
sh,save,cost=.20,.20,25
c=campaign(sh,save,cost); print("model campaign",c)
rnd=dict(churners=int(N*sh*d.y.mean()),saved=int(N*sh*d.y.mean()*save))
rnd["gross"]=round(rnd["saved"]*ARPU*12); rnd["spend"]=N*sh*cost; rnd["net"]=round(rnd["gross"]-rnd["spend"])
rnd["roi"]=round(rnd["gross"]/rnd["spend"]-1,2); print("random campaign",rnd)
equiv=int(c["churners"]/d.y.mean()); print("random contacts needed to reach same churners:",equiv,"spend $%.2fM"%(equiv*cost/1e6))
# EV-optimal threshold
for cost_ in [10,25,40]:
    ev=d.p*save*d.rev*12-cost_
    print(f"cost ${cost_}: contact if p>{(cost_/(save*ARPU*12)):.3f} -> {(ev>0).mean():.0%} of base, net ${ev[ev>0].sum()/1e6:.2f}M")
# value-weighted ranking vs probability ranking
k=int(N*.20)
for name,col in [("risk-only","p"),("risk x value","p_times_rev")]:
    d[col]=d.p*d.rev if col=="p_times_rev" else d.p
    s=d.nlargest(k,col); saved=s.y.sum()*save
    print(f"{name:12} churners={s.y.sum():.0f} saved={saved:.0f} gross=${saved*s.rev.mean()*12/1e6:.2f}M")
json.dump(dict(tiers={k:dict(n=int(v.n),rate=round(float(v.rate),3),arpu=round(float(v.arpu),1),
  rev_at_risk=round(float(v.rev_at_risk))) for k,v in t.iterrows()},
  total_rev_at_risk=round(float(t.rev_at_risk.sum())),
  campaign=c,random=rnd,equiv_contacts=equiv,assumptions=dict(save_rate=save,cost_per_contact=cost,horizon_months=12)),
  open("results_econ.json","w"),indent=1)
