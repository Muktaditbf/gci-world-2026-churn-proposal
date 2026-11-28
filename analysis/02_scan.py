import pandas as pd, numpy as np, warnings
warnings.filterwarnings("ignore")
df=pd.read_parquet("data/merged.parquet")
base=df.churn.mean()
print("base",round(base,4))
# categorical pockets
rows=[]
for c in df.select_dtypes(include="object").columns:
    g=df.groupby(c,dropna=False).churn.agg(["mean","size"])
    g=g[g["size"]>=800]
    if len(g)<2: continue
    hi=g["mean"].idxmax(); lo=g["mean"].idxmin()
    rows.append((c,str(hi),round(g.loc[hi,"mean"],3),int(g.loc[hi,"size"]),str(lo),round(g.loc[lo,"mean"],3),int(g.loc[lo,"size"])))
for r in sorted(rows,key=lambda x:-abs(x[2]-x[5]))[:12]: print(r)
print("\n-- numeric deciles (churn rate spread) --")
out=[]
for c in ["months","eqpdays","rev_Mean","mou_Mean","totmrc_Mean","custcare_Mean","change_mou","change_rev","hnd_price","income","lor","avg3rev","avg6rev","drop_blk_Mean","complete_Mean"]:
    s=df[[c,"churn"]].dropna()
    if s[c].nunique()<5: continue
    try: q=pd.qcut(s[c],10,duplicates="drop")
    except Exception: continue
    g=s.groupby(q,observed=True).churn.mean()
    out.append((c,round(g.iloc[0],3),round(g.iloc[-1],3),round(g.max()-g.min(),3)))
for r in sorted(out,key=lambda x:-x[3]): print(r)
