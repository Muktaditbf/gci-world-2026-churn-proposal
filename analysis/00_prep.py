import pandas as pd, numpy as np, json, os, warnings
warnings.filterwarnings("ignore")
R=os.environ.get("DATA_DIR","Final Assignment/telecom")
c=pd.read_csv(f"{R}/Client.csv"); r=pd.read_csv(f"{R}/Record.csv")
df=r.merge(c,on="Customer_ID",how="inner")
try:
    df.to_parquet("data/merged.parquet",index=False); print("cache: parquet")
except Exception as e:
    df.to_pickle("data/merged.pkl"); print("cache: pickle")
print("shape",df.shape,"churn",round(df.churn.mean(),4))
print("dtypes",df.dtypes.value_counts().to_dict())
obj=df.select_dtypes(include="object").columns.tolist()
print("object cols",[(o,int(df[o].nunique())) for o in obj])
print("missing>5%:",{k:round(v,3) for k,v in df.isna().mean().items() if v>0.05})
num=df.select_dtypes(include=np.number)
cor=num.corrwith(num.churn).abs().drop("churn").sort_values(ascending=False)
print("top corr w/ churn:\n",cor.head(18).round(3).to_string())
# near-duplicate pairs
cm=num.corr().abs().where(~np.eye(len(num.columns),dtype=bool))
pairs=[(a,b,round(cm.loc[a,b],3)) for i,a in enumerate(cm.columns) for b in cm.columns[i+1:] if cm.loc[a,b]>0.98]
print("near-dup pairs:",len(pairs),pairs[:12])
