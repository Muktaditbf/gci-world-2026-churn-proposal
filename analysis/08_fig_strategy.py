import pandas as pd, numpy as np, json, sys; sys.path.insert(0,"analysis")
from style import *
raw=pd.read_parquet("data/merged.parquet"); p=np.load("data/oof_xgb.npy")
d=pd.DataFrame({"p":p,"y":raw.churn.values,"rev":raw.rev_Mean.fillna(raw.rev_Mean.median()).values})
d["rev"]=d.rev.clip(upper=d.rev.quantile(.99))  # winsorise: top 1% revenue capped
N=len(d); k=int(N*.20); SAVE=.20; COST=25; H=12
def run(sort_col):
    s=d.sort_values(sort_col,ascending=False).iloc[:k]
    saved=s.y.sum()*SAVE; gross=saved*s.rev.mean()*H; spend=k*COST
    return dict(churners=int(s.y.sum()),saved=int(round(saved)),arpu=round(float(s.rev.mean()),1),
                gross=round(float(gross)),spend=spend,net=round(float(gross)-spend),
                roi=round(float(gross)/spend-1,2))
d["v"]=d.p*d.rev
rnd=dict(churners=int(k*d.y.mean()),saved=int(round(k*d.y.mean()*SAVE)))
rnd["arpu"]=round(float(d.rev.mean()),1); rnd["gross"]=round(rnd["saved"]*rnd["arpu"]*H)
rnd["spend"]=k*COST; rnd["net"]=rnd["gross"]-rnd["spend"]; rnd["roi"]=round(rnd["gross"]/rnd["spend"]-1,2)
res=dict(random=rnd,risk_only=run("p"),risk_value=run("v"),k=k,save=SAVE,cost=COST,horizon=H,
         base_arpu=round(float(d.rev.mean()),2))
for kk in ["random","risk_only","risk_value"]: print(kk,res[kk])

fig,ax=plt.subplots(figsize=(8.8,4.4))
names=["Random\n(no model)","Churn risk\nonly","Churn risk x\nrevenue"]
vals=[res["random"]["gross"]/1e6,res["risk_only"]["gross"]/1e6,res["risk_value"]["gross"]/1e6]
cols=[LIGHT,MID,TEAL]
b=ax.bar(range(3),vals,color=cols,width=.55)
for i,v in enumerate(vals):
    ax.text(i,v+.06,f"${v:.2f}M",ha="center",fontsize=15,weight="bold",color=INK)
ax.set_xticks(range(3)); ax.set_xticklabels(names,fontsize=11)
ax.set_ylabel("12-month revenue saved"); ax.set_ylim(0,max(vals)*1.28)
ax.set_yticks([0,1,2,3,4]); ax.set_yticklabels(["$0","$1M","$2M","$3M","$4M"]); ax.grid(axis="x",visible=False); ax.set_xlim(-.6,2.85)
ax.set_title("Same budget, same 20,000 contacts — ranking by value nearly doubles the return")
ax.annotate("",xy=(2.42,vals[2]-.1),xytext=(2.42,vals[1]+.1),arrowprops=dict(arrowstyle="<->",color=ORANGE,lw=1.4))
ax.text(2.52,(vals[2]+vals[1])/2,f"+{(vals[2]/vals[1]-1)*100:.0f}%",color=ORANGE,fontsize=12,weight="bold",va="center")
fig.savefig("figures/f9_strategy.png"); plt.close(fig)

# tier table figure -> skip chart, export numbers
d["tier"]=pd.cut(d.p,[0,.40,.60,.75,1.01],labels=["Low","Watch","High","Critical"])
t=d.groupby("tier",observed=True).agg(n=("y","size"),rate=("y","mean"),arpu=("rev","mean"))
t["rar"]=t.n*t.rate*t.arpu*H
print(t.round(0).to_string())
res["tiers"]={i:dict(n=int(r.n),rate=round(float(r.rate),3),arpu=round(float(r.arpu),1),
   rev_at_risk=round(float(r.rar))) for i,r in t.iterrows()}
res["total_rev_at_risk"]=round(float(t.rar.sum()))
json.dump(res,open("results_econ.json","w"),indent=1)
