import pandas as pd, numpy as np, json, warnings, time
warnings.filterwarnings("ignore")
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, accuracy_score, brier_score_loss
from xgboost import XGBClassifier

df=pd.read_parquet("data/merged.parquet").drop(columns=["Customer_ID"])
y=df.pop("churn").astype(int)
obj=df.select_dtypes(include="object").columns.tolist()
for o in obj: df[o]=pd.factorize(df[o].astype(str))[0]
df.loc[df[obj].lt(0).any(axis=1)]=np.nan
miss=[c for c in df.columns if df[c].isna().mean()>0.05]
for c in miss: df[f"{c}_na"]=df[c].isna().astype(int)

# ---- feature engineering
eps=1e-6
df["tenure_yrs"]=df.months/12
df["eqp_ratio"]=df.eqpdays/(df.months*30+eps)
df["eqp_per_handset"]=df.eqpdays/(df.phones+eps)
df["use_trend_3v6"]=df.avg3mou/(df.avg6mou+eps)
df["rev_trend_3v6"]=df.avg3rev/(df.avg6rev+eps)
df["qty_trend_3v6"]=df.avg3qty/(df.avg6qty+eps)
df["rev_per_min"]=df.rev_Mean/(df.mou_Mean+eps)
df["rev_per_call"]=df.rev_Mean/(df.complete_Mean+eps)
df["min_per_call"]=df.mou_Mean/(df.complete_Mean+eps)
df["care_per_month"]=df.custcare_Mean/(df.months+eps)
df["care_share"]=df.cc_mou_Mean/(df.mou_Mean+eps)
df["fail_rate"]=(df.drop_blk_Mean+df.blck_vce_Mean+df.blck_dat_Mean)/(df.attempt_Mean+eps)
df["drop_rate"]=(df.drop_vce_Mean+df.drop_dat_Mean)/(df.attempt_Mean+eps)
df["unan_rate"]=(df.unan_vce_Mean+df.unan_dat_Mean)/(df.attempt_Mean+eps)
df["overage_share"]=df.ovrrev_Mean/(df.rev_Mean+eps)
df["roam_share"]=df.roam_Mean/(df.complete_Mean+eps)
df["data_share"]=df.mou_cdat_Mean/(df.mou_Mean+eps)
df["hnd_per_tenure"]=df.hnd_price/(df.avgrev+eps)
df["rev_vs_tenure_avg"]=df.rev_Mean/(df.avgrev+eps)
df["mou_vs_tenure_avg"]=df.mou_Mean/(df.avgmou+eps)
df["mrc_share"]=df.totmrc_Mean/(df.rev_Mean+eps)
df["equip_value_ratio"]=df.hnd_price/(df.eqpdays+eps)
df["hh_load"]=df.actvsubs/(df.uniqsubs+eps)
df=df.replace([np.inf,-np.inf],np.nan)

X=df; print("features",X.shape)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.3,random_state=42,stratify=y)

def rep(name,p):
    acc=accuracy_score(yte,(p>=.5).astype(int)); auc=roc_auc_score(yte,p)
    k=int(len(p)*0.1); idx=np.argsort(-p)[:k]
    prec=yte.values[idx].mean()
    print(f"{name:10} AUC={auc:.4f} ACC={acc:.4f} Brier={brier_score_loss(yte,p):.4f} recall@10%={prec:.4f}")
    return dict(model=name,auc=round(auc,4),acc=round(acc,4),brier=round(brier_score_loss(yte,p),4),prec_at_10=round(float(prec),4))

res=[]
lr=Pipeline([("i",SimpleImputer(strategy="median")),("s",StandardScaler()),
             ("m",LogisticRegression(max_iter=2000,C=1.0))]).fit(Xtr,ytr)
res.append(rep("LogReg",lr.predict_proba(Xte)[:,1]))

t=time.time()
xgb=XGBClassifier(n_estimators=600,learning_rate=0.04,max_depth=5,subsample=0.8,
    colsample_bytree=0.8,min_child_weight=5,reg_lambda=1.0,eval_metric="auc",
    early_stopping_rounds=50,random_state=42,n_jobs=12,tree_method="hist")
xgb.fit(Xtr,ytr,eval_set=[(Xte,yte)],verbose=False)
p=xgb.predict_proba(Xte)[:,1]; res.append(rep("XGBoost",p)); print("fit %.0fs best_iter %d"%(time.time()-t,xgb.best_iteration))

json.dump(res,open("results_models.json","w"),indent=1)
imp=pd.Series(xgb.feature_importances_,index=X.columns).sort_values(ascending=False)
print("\ntop 20 gain-free importance:\n",imp.head(20).round(4).to_string())
print("\nbaseline majority acc", round(max(yte.mean(),1-yte.mean()),4))
