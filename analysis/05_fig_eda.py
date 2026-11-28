import pandas as pd, numpy as np, sys; sys.path.insert(0,"analysis")
from style import *
df=pd.read_parquet("data/merged.parquet"); base=df.churn.mean()

def base_note(ax,horiz=False):
    if horiz:
        ax.text(base,len(ax.patches)-0.45,f"  base {base*100:.1f}%",color=ORANGE,fontsize=9,va="bottom")
    else:
        ax.text(0,base+.015,f"base rate {base*100:.1f}%",color=ORANGE,fontsize=9,va="bottom",
                bbox=dict(fc="white",ec="none",pad=1.5))

def bars(labels,rates,title,xlabel,fname,color=ORANGE,npos="la"):
    fig,ax=plt.subplots(figsize=(9.4,4.3))
    ax.bar(range(len(rates)),rates,color=color,width=.66)
    ax.axhline(base,color=INK,ls=(0,(4,3)),lw=1.2,zorder=0)
    ax.set_xticks(range(len(rates))); ax.set_xticklabels(labels,fontsize=10)
    ax.yaxis.set_major_formatter(pct); ax.set_ylim(0,max(rates)*1.25)
    for i,v in enumerate(rates): ax.text(i,v-0.035,f"{v*100:.0f}%",ha="center",fontsize=10.5,color="white",weight="bold")
    ax.set_title(title); ax.set_xlabel(xlabel); ax.set_ylabel("churn rate"); ax.grid(axis="x",visible=False)
    if npos=="la":
        ax.text(0,base+.012,f"base rate {base*100:.1f}%",color=INK,fontsize=8.8,va="bottom",ha="left",
                bbox=dict(fc="white",ec="none",pad=1.2))
    else:
        ax.text(len(rates)-0.55,base-.008,f"base rate {base*100:.1f}%",color=INK,fontsize=8.8,va="top",ha="right",
                bbox=dict(fc="white",ec="none",pad=1.2))
    fig.savefig(f"figures/{fname}"); plt.close(fig)

# F1 donut
fig,ax=plt.subplots(figsize=(5.6,4.2))
ax.pie([base,1-base],startangle=90,counterclock=False,colors=[ORANGE,LIGHT],
       wedgeprops=dict(width=.30,edgecolor="white"))
ax.text(0,.10,f"{base*100:.1f}%",ha="center",va="center",fontsize=32,weight="bold",color=INK)
ax.text(0,-.16,"churned in 60 days",ha="center",va="center",fontsize=9.5,color=GREY)

fig.savefig("figures/f1_overview.png"); plt.close(fig)

# F2 equipment age buckets
b=pd.cut(df.eqpdays,[-10,90,180,365,730,2000],labels=["<3 mo","3-6 mo","6-12 mo","1-2 yr","2+ yr"])
g=df.groupby(b,observed=True).churn.mean()
bars(list(g.index),g.values,"Handset age is the strongest lever the company controls",
     "age of current handset","f2_eqpdays.png",ORANGE)

# F3 handset price quartiles
b=pd.qcut(df.hnd_price,5,duplicates="drop")
g=df.groupby(b,observed=True).agg(r=("churn","mean"),m=("hnd_price","median"))
bars([f"${v:,.0f}" for v in g.m],g.r.values,"Cheap devices churn more than premium ones",
     "handset price (quintile median)","f3_price.png",MID,npos="rb")

# F4 usage quintiles
b=pd.qcut(df.mou_Mean,5,duplicates="drop")
g=df.groupby(b,observed=True).agg(r=("churn","mean"),m=("mou_Mean","median"))
bars([f"{v:,.0f}" for v in g.m],g.r.values,"Light users leave; heavy users stay",
     "monthly minutes of use (quintile median)","f4_usage.png",TEAL,npos="rb")

# F5 tenure
d=df.copy(); d["tb"]=pd.cut(d.months,[6,9,12,15,18,21,24,30,36,61],include_lowest=True)
g=d.groupby("tb",observed=True).agg(r=("churn","mean"),n=("churn","size"))
fig,ax=plt.subplots(figsize=(9.4,4.3))
ax.plot(range(len(g)),g.r,color=TEAL,marker="o",lw=2.6,ms=7,zorder=3)
ax.axhline(base,color=INK,ls=(0,(4,3)),lw=1.1)
ax.set_xticks(range(len(g)))
ax.set_xticklabels([f"{int(np.ceil(i.left))}-{int(i.right)}" for i in g.index],fontsize=9.5)
ax.yaxis.set_major_formatter(pct); ax.set_ylim(0.18,0.68)
ax.set_title("Danger zone: month 9-12, when introductory pricing ends")
ax.set_xlabel("months in service"); ax.set_ylabel("churn rate"); ax.grid(axis="x",visible=False)
ax.text(2.55,base-0.042,f"base {base*100:.1f}%",color=INK,fontsize=9)
i=int(np.argmax(g.r)); ax.annotate(f"{g.r.iloc[i]*100:.0f}%",(i,g.r.iloc[i]),textcoords="offset points",xytext=(0,11),ha="center",fontsize=10,color=INK,weight="bold")
ax.annotate(f"{g.r.iloc[0]*100:.0f}%",(0,g.r.iloc[0]),textcoords="offset points",xytext=(0,-18),ha="center",fontsize=9.5,color=GREY)
ax.annotate("risk eases after year one",(len(g)-1,g.r.iloc[-1]),textcoords="offset points",xytext=(-6,-20),ha="right",fontsize=9,color=GREY)
fig.savefig("figures/f5_tenure.png"); plt.close(fig)

# F6 credit class
d=df.copy(); d["cg"]=d.crclscod.astype(str).str[0]
g=d.groupby("cg").agg(r=("churn","mean"),n=("churn","size")); g=g[g.n>=1500].sort_values("r")
fig,ax=plt.subplots(figsize=(6.0,4.0))
ax.barh(range(len(g)),g.r,color=[ORANGE if v>base else MID for v in g.r],height=.62)
ax.axvline(base,color=INK,ls=(0,(4,3)),lw=1.2)
ax.set_yticks(range(len(g))); ax.set_yticklabels([f"Class {i}" for i in g.index],fontsize=9.5)
ax.xaxis.set_major_formatter(pct); ax.set_xlim(0,0.72); ax.grid(axis="y",visible=False)
ax.set_title("Credit class separates risk cleanly"); ax.set_xlabel("churn rate")
for i,v in enumerate(g.r): ax.text(v+.008,i,f"{v*100:.0f}%",va="center",fontsize=9,color=INK)
fig.savefig("figures/f6_credit.png"); plt.close(fig)
print("ok")
