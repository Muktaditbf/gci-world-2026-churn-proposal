import pandas as pd, numpy as np, json, sys; sys.path.insert(0,"analysis")
from style import *
from features import build, nice
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, accuracy_score, brier_score_loss
from xgboost import XGBClassifier

raw=pd.read_parquet("data/merged.parquet")
X,y=build(raw); print("X",X.shape)
cv=StratifiedKFold(5,shuffle=True,random_state=42)
xgb=XGBClassifier(n_estimators=311,learning_rate=0.04,max_depth=5,subsample=0.8,colsample_bytree=0.8,
  min_child_weight=5,reg_lambda=1.0,eval_metric="auc",random_state=42,n_jobs=12,tree_method="hist")
lr=Pipeline([("i",SimpleImputer(strategy="median")),("s",StandardScaler()),("m",LogisticRegression(max_iter=2000))])
p_x=cross_val_predict(xgb,X,y,cv=cv,method="predict_proba",n_jobs=5)[:,1]
p_l=cross_val_predict(lr,X,y,cv=cv,method="predict_proba",n_jobs=5)[:,1]
folds=[roc_auc_score(y[te],p_x[te]) for _,te in cv.split(X,y)]
print("xgb cv auc %.4f sd %.4f"%(np.mean(folds),np.std(folds)),"lr %.4f"%roc_auc_score(y,p_l))

d=pd.DataFrame({"p":p_x,"pl":p_l,"y":y.values,"rev":raw.rev_Mean.fillna(raw.rev_Mean.median()).values,
                "eqp":raw.eqpdays.values,"months":raw.months.values})
d=d.sort_values("p",ascending=False).reset_index(drop=True)
base=d.y.mean(); n=len(d)
lift=[]
for k in [0.05,0.10,0.20,0.30,0.50,1.00]:
    t=d.iloc[:int(n*k)]; lift.append(dict(pct=int(k*100),n=len(t),churn=round(t.y.mean(),3),
      lift=round(t.y.mean()/base,2),captured=round(t.y.sum()/d.y.sum(),3),rev=round(t.rev.sum())))
print(pd.DataFrame(lift).to_string(index=False))

# F7 gains curve
xs=np.arange(1,101); ys=[d.y.values[:int(n*x/100)].sum()/d.y.sum() for x in xs]
fig,ax=plt.subplots(figsize=(8.6,4.4))
ax.plot(xs,ys,color=TEAL,lw=2.8,label="Model ranking")
ax.plot([0,100],[0,1],color=GREY,ls=(0,(3,3)),lw=1.5,label="Random contact")
ax.fill_between(xs,ys,np.array(xs)/100,color=TEAL,alpha=.10)
for x in [10,20,30]:
    v=ys[x-1]; ax.plot([x,x],[0,v],color=ORANGE,lw=1,ls=":")
    ax.plot(x,v,"o",color=ORANGE,ms=6)
    ax.annotate(f"top {x}% -> {v*100:.0f}% of churners",(x,v),textcoords="offset points",xytext=(11,-3),fontsize=9.5,color=ORANGE,bbox=dict(fc="white",ec="none",pad=1.5))
ax.set_xlabel("% of customer base contacted (highest risk first)"); ax.set_ylabel("% of all churners reached")
ax.yaxis.set_major_formatter(pct); ax.set_xticks([0,20,40,60,80,100]); ax.set_xticklabels(["0%","20%","40%","60%","80%","100%"]); ax.set_xlim(0,100); ax.set_ylim(0,1.02)
ax.set_title("The model concentrates churn risk into a small, callable list")
ax.legend(loc="lower right")
fig.savefig("figures/f7_gains.png"); plt.close(fig)

# importance
xgb.fit(X,y)
imp=pd.Series(xgb.feature_importances_,index=X.columns).sort_values(ascending=False).head(12)[::-1]
fig,ax=plt.subplots(figsize=(8.4,4.8))
cols=[ORANGE if i=="eqpdays" else TEAL for i in imp.index]
ax.barh(range(len(imp)),imp.values,color=cols,height=.66)
ax.set_yticks(range(len(imp))); ax.set_yticklabels([nice(i) for i in imp.index],fontsize=10)
ax.grid(axis="y",visible=False); ax.set_xlabel("relative importance (share of splits)")
fig.savefig("figures/f8_importance.png"); plt.close(fig)

# tiers
d["tier"]=pd.cut(d.p,[0,.40,.60,.75,1.01],labels=["Low","Watch","High","Critical"])
t=d.groupby("tier",observed=True).agg(n=("y","size"),rate=("y","mean"),rev=("rev","mean"))
fig,ax=plt.subplots(figsize=(8.6,4.2))
x=np.arange(len(t)); w=.38
ax.bar(x-w/2,t.n/t.n.sum(),w,color=LIGHT,label="share of base")
ax.bar(x+w/2,t.rate,w,color=ORANGE,label="churn rate")
for i,(a,b) in enumerate(zip(t.n/t.n.sum(),t.rate)):
    ax.text(i-w/2,a+.012,f"{a*100:.0f}%",ha="center",fontsize=9.5,color=INK)
    ax.text(i+w/2,b+.012,f"{b*100:.0f}%",ha="center",fontsize=9.5,color=INK,weight="bold")
ax.set_xticks(x); ax.set_xticklabels(t.index,fontsize=10.5)
ax.yaxis.set_major_formatter(pct); ax.set_ylim(0,1.0); ax.grid(axis="x",visible=False)
ax.set_title("Four risk tiers the retention team can act on")
ax.legend(loc="upper left",ncol=2)
fig.savefig("figures/f9_tiers.png"); plt.close(fig)

# economics
ARPU=d.rev.mean(); N=n
def econ(share,save,cost,arpu=ARPU,months=12):
    k=int(N*share); t=d.iloc[:k]
    saved=t.y.sum()*save; gross=saved*arpu*months; spend=k*cost
    return gross,spend,gross-spend
saves=[.10,.15,.20,.25,.30]; costs=[10,15,25,40]
M=np.array([[(lambda g,s,net:net)(*econ(.20,s,c))/1e6 for s in saves] for c in costs])
fig,ax=plt.subplots(figsize=(8.0,3.8))
from matplotlib.colors import LinearSegmentedColormap
cmap=LinearSegmentedColormap.from_list("t",["#C2410C","#F4F6F9","#0F7B6C"])
im=ax.imshow(M,cmap=cmap,aspect="auto",vmin=-1.0,vmax=3.2)
ax.set_xticks(range(len(saves))); ax.set_xticklabels([f"{s:.0%}" for s in saves])
ax.set_yticks(range(len(costs))); ax.set_yticklabels([f"${c}" for c in costs])
ax.set_xlabel("save rate achieved"); ax.set_ylabel("cost per contact")
for i in range(len(costs)):
    for j in range(len(saves)):
        ax.text(j,i,f"${M[i,j]:.1f}M",ha="center",va="center",fontsize=10.5,
                color="white" if M[i,j]>2.2 or M[i,j]<0.1 else INK,weight="semibold")
ax.grid(False)
fig.savefig("figures/f10_sensitivity.png"); plt.close(fig)

res=dict(n=n,n_features=int(X.shape[1]),base=round(float(base),4),arpu=round(float(ARPU),2),
  cv_auc=round(float(np.mean(folds)),4),cv_sd=round(float(np.std(folds)),4),
  lr_auc=round(float(roc_auc_score(y,p_l)),4),
  acc=round(float(accuracy_score(y,(p_x>=.5).astype(int))),4),
  brier=round(float(brier_score_loss(y,p_x)),4),
  lift=lift,tiers={k:dict(n=int(v.n),rate=round(float(v.rate),3),rev=round(float(v.rev),2)) for k,v in t.iterrows()},
  top_features=[[nice(i),round(float(v),4)] for i,v in imp[::-1].items()])
json.dump(res,open("results.json","w"),indent=1)
np.save("data/oof_xgb.npy",p_x)
print(json.dumps({k:v for k,v in res.items() if k not in("lift","tiers","top_features")},indent=1))
print("tiers",res["tiers"])
print("top",res["top_features"][:6])
