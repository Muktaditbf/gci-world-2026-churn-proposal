import pandas as pd, numpy as np, json, warnings
warnings.filterwarnings("ignore")
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier
df=pd.read_parquet("data/merged.parquet").drop(columns=["Customer_ID"])
y=df.pop("churn").astype(int)
obj=df.select_dtypes(include="object").columns.tolist()
for o in obj: df[o]=pd.factorize(df[o].astype(str))[0]
miss=[c for c in df.columns if df[c].isna().mean()>0.05]
for c in miss: df[f"{c}_na"]=df[c].isna().astype(int)
eps=1e-6
df["tenure_yrs"]=df.months/12; df["eqp_ratio"]=df.eqpdays/(df.months*30+eps)
df["use_trend_3v6"]=df.avg3mou/(df.avg6mou+eps); df["rev_trend_3v6"]=df.avg3rev/(df.avg6rev+eps)
df["qty_trend_3v6"]=df.avg3qty/(df.avg6qty+eps); df["rev_per_min"]=df.rev_Mean/(df.mou_Mean+eps)
df["rev_per_call"]=df.rev_Mean/(df.complete_Mean+eps); df["min_per_call"]=df.mou_Mean/(df.complete_Mean+eps)
df["care_per_month"]=df.custcare_Mean/(df.months+eps); df["care_share"]=df.cc_mou_Mean/(df.mou_Mean+eps)
df["fail_rate"]=(df.drop_blk_Mean+df.blck_vce_Mean+df.blck_dat_Mean)/(df.attempt_Mean+eps)
df["drop_rate"]=(df.drop_vce_Mean+df.drop_dat_Mean)/(df.attempt_Mean+eps)
df["unan_rate"]=(df.unan_vce_Mean+df.unan_dat_Mean)/(df.attempt_Mean+eps)
df["overage_share"]=df.ovrrev_Mean/(df.rev_Mean+eps); df["roam_share"]=df.roam_Mean/(df.complete_Mean+eps)
df["data_share"]=df.mou_cdat_Mean/(df.mou_Mean+eps); df["hnd_per_tenure"]=df.hnd_price/(df.avgrev+eps)
df["rev_vs_tenure_avg"]=df.rev_Mean/(df.avgrev+eps); df["mou_vs_tenure_avg"]=df.mou_Mean/(df.avgmou+eps)
df["mrc_share"]=df.totmrc_Mean/(df.rev_Mean+eps); df["equip_value_ratio"]=df.hnd_price/(df.eqpdays+eps)
df["hh_load"]=df.actvsubs/(df.uniqsubs+eps); df=df.replace([np.inf,-np.inf],np.nan)
Xtr,Xte,ytr,yte=train_test_split(df,y,test_size=0.3,random_state=42,stratify=y)
m=XGBClassifier(n_estimators=311,learning_rate=0.04,max_depth=5,subsample=0.8,colsample_bytree=0.8,
 min_child_weight=5,reg_lambda=1.0,eval_metric="auc",random_state=42,n_jobs=12,tree_method="hist").fit(Xtr,ytr)
p=m.predict_proba(Xte)[:,1]
d=pd.DataFrame({"p":p,"y":yte.values,"rev":Xte.rev_Mean.fillna(Xte.rev_Mean.median()).values})
d=d.sort_values("p",ascending=False).reset_index(drop=True)
base=d.y.mean(); n=len(d)
rows=[]
for k in [0.05,0.10,0.15,0.20,0.30,0.40,0.50]:
    t=d.iloc[:int(n*k)]
    rows.append(dict(top=f"{int(k*100)}%",n=len(t),churn_rate=round(t.y.mean(),3),
      lift=round(t.y.mean()/base,2),captured=round(t.y.sum()/d.y.sum(),3),
      rev_at_risk=round(t.rev.sum(),0)))
print(pd.DataFrame(rows).to_string(index=False))
print("\nbase churn",round(base,3),"mean ARPU top20%",round(d.iloc[:20000].rev.mean(),1),"overall",round(d.rev.mean(),1))
# economics: 30k customers (30%) campaign
for save in [0.10,0.20,0.30]:
    for cost in [15,25,40]:
        t=d.iloc[:30000]; churners=t.y.sum()
        saved=churners*save; gross=saved*t.rev.mean()*12; spend=30000*cost
        print(f"save={save:.0%} cost=${cost}: churners={churners:.0f} saved={saved:.0f} gross=${gross/1e6:.2f}M spend=${spend/1e6:.2f}M net=${(gross-spend)/1e6:.2f}M roi={(gross/spend-1):.0%}")
json.dump(rows,open("results_lift.json","w"),indent=1)
