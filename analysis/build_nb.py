import nbformat as nbf
nb=nbf.v4.new_notebook(); C=[]
def md(s): C.append(nbf.v4.new_markdown_cell(s.strip()))
def co(s): C.append(nbf.v4.new_code_cell(s.strip()))

md("""
# Company A — Churn Intelligence PoC
**Author:** Muktadi · **Data:** Company A extract, 100,000 customers × 100 attributes

This notebook reproduces every number in the accompanying deck. It runs end to end in about two minutes on a laptop.

**Structure**
1. Setup and data loading
2. Exploratory analysis — what drives churn
3. Problem definition
4. Feature engineering
5. Model training and evaluation
6. From scores to a business decision
7. Summary
""")

co("""
import pandas as pd, numpy as np, matplotlib.pyplot as plt, warnings
warnings.filterwarnings("ignore")

from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, accuracy_score, brier_score_loss
from xgboost import XGBClassifier

pd.set_option("display.max_columns", 120)
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})

# Locate the data: works whether the notebook sits next to the folder or inside it.
# Edit DATA by hand if the CSVs live somewhere else.
from pathlib import Path
DATA = Path("Final Assignment/telecom")
for base in [Path("."), Path(".."), Path("../..")]:
    if (base / "Final Assignment" / "telecom" / "Client.csv").exists():
        DATA = base / "Final Assignment" / "telecom"
        break
print("Data folder:", DATA.resolve())
SEED = 42
""")

md("## 1. Load and merge\n`Client.csv` holds account-level attributes, `Record.csv` holds usage and the `churn` target. Both are one row per customer, joined on `Customer_ID`.")

co("""
client = pd.read_csv(f"{DATA}/Client.csv")
record = pd.read_csv(f"{DATA}/Record.csv")
df = record.merge(client, on="Customer_ID", how="inner")

print(f"Client: {client.shape}   Record: {record.shape}   Merged: {df.shape}")
print(f"Churn rate: {df.churn.mean():.1%}")
df[["rev_Mean", "mou_Mean", "months", "eqpdays", "custcare_Mean"]].describe().round(1)
""")

md("## 2. Exploratory analysis\nChurn is almost perfectly balanced (49.6%), which is unusual for telecom and means accuracy is a fair metric. It also means a do-nothing model scores 50.4%.")

co("""
print(df.churn.value_counts(normalize=True).round(3).to_string())

fig, ax = plt.subplots(figsize=(4.2, 3.6))
ax.pie([df.churn.mean(), 1 - df.churn.mean()], startangle=90, counterclock=False,
       colors=["#C2410C", "#E8EDF2"], wedgeprops=dict(width=.32, edgecolor="white"))
ax.text(0, .06, f"{df.churn.mean():.1%}", ha="center", fontsize=22, weight="bold", color="#10233A")
ax.set_title("Churn within 60 days")
plt.show()
""")

md("Missing values are concentrated in demographic fields. Rather than impute them, we keep a missing-flag and let the model decide whether the absence itself carries signal.")

co("""
miss = (df.isna().mean().sort_values(ascending=False) * 100).round(1)
print(miss[miss > 5].to_string())
""")

md("### 2.1 Handset age\nEquipment age is the strongest single signal in the data, and the easiest to act on.")

co("""
b = pd.cut(df.eqpdays, [-10, 90, 180, 365, 730, 2000], labels=["<3 mo", "3-6 mo", "6-12 mo", "1-2 yr", "2+ yr"])
g = df.groupby(b, observed=True).churn.mean()

fig, ax = plt.subplots(figsize=(7, 3.4))
ax.bar(range(len(g)), g.values, color="#C2410C", width=.62)
ax.axhline(df.churn.mean(), color="#10233A", ls="--", lw=1)
ax.set_xticks(range(len(g))); ax.set_xticklabels(g.index)
ax.set_ylabel("churn rate"); ax.set_xlabel("age of current handset")
ax.set_title("Handset age vs churn")
for i, v in enumerate(g.values): ax.text(i, v - .035, f"{v:.0%}", ha="center", color="white", weight="bold")
plt.show()
print(g.round(3).to_string())
""")

md("### 2.2 Tenure\nRisk is not highest at sign-up — it peaks in months 9-12, consistent with an introductory offer expiring.")

co("""
d = df.copy(); d["tb"] = pd.cut(d.months, [6, 9, 12, 15, 18, 21, 24, 30, 36, 61], include_lowest=True)
g2 = d.groupby("tb", observed=True).churn.mean()

fig, ax = plt.subplots(figsize=(7, 3.2))
ax.plot(range(len(g2)), g2.values, marker="o", color="#0F7B6C", lw=2)
ax.axhline(df.churn.mean(), color="#10233A", ls="--", lw=1)
ax.set_xticks(range(len(g2)))
ax.set_xticklabels([f"{int(np.ceil(i.left))}-{int(i.right)}" for i in g2.index], fontsize=8)
ax.set_xlabel("months in service"); ax.set_ylabel("churn rate"); ax.set_title("Tenure vs churn")
plt.show()
print(g2.round(3).to_string())
""")

md("### 2.3 Device price, usage and credit class")
co("""
fig, axes = plt.subplots(1, 2, figsize=(11, 3.2))
for ax, col, title in zip(axes, ["hnd_price", "mou_Mean"], ["Handset price", "Monthly minutes of use"]):
    q = pd.qcut(df[col], 5, duplicates="drop")
    gg = df.groupby(q, observed=True).agg(r=("churn", "mean"), m=(col, "median"))
    ax.bar(range(len(gg)), gg.r, color="#3E5C76", width=.6)
    ax.axhline(df.churn.mean(), color="#10233A", ls="--", lw=1)
    ax.set_xticks(range(len(gg))); ax.set_xticklabels([f"{v:,.0f}" for v in gg.m], fontsize=8)
    ax.set_title(title); ax.set_ylim(0, .7)
plt.tight_layout(); plt.show()

d["cg"] = d.crclscod.astype(str).str[0]
print(d.groupby("cg").churn.agg(["mean", "size"]).query("size >= 1500").round(3).to_string())
""")

md("""
## 3. Problem definition

**Business objective:** reduce avoidable churn among customers whose revenue is worth protecting.

**ML task:** binary classification — will this customer churn in the next 31-60 days?

**Why churn and not revenue:** churn is the upstream driver of revenue loss, it is recorded directly in the data, and it is the one outcome the retention team can influence within a quarter. Revenue decline is a consequence, not a lever.

**Cost asymmetry:** a missed churner costs a year of revenue (about $700); a wasted contact costs about $25. The model should therefore be judged on ranking quality, not raw accuracy.
""")

md("## 4. Feature engineering\nRatios and trends the business already understands, plus missing-value flags.")

co("""
EPS = 1e-6

def build(raw):
    df = raw.copy().drop(columns=["Customer_ID"])
    y = df.pop("churn").astype(int)
    obj = df.select_dtypes(include="object").columns.tolist()
    for c in obj: df[c] = pd.factorize(df[c].astype(str))[0]
    df.loc[df[obj].lt(0).any(axis=1), obj] = np.nan
    for c in [c for c in df.columns if df[c].isna().mean() > 0.05]:
        df[f"{c}_na"] = df[c].isna().astype(int)
    df["eqp_ratio"]         = df.eqpdays / (df.months * 30 + EPS)
    df["eqp_per_handset"]   = df.eqpdays / (df.phones + EPS)
    df["use_trend_3v6"]     = df.avg3mou / (df.avg6mou + EPS)
    df["rev_trend_3v6"]     = df.avg3rev / (df.avg6rev + EPS)
    df["qty_trend_3v6"]     = df.avg3qty / (df.avg6qty + EPS)
    df["rev_per_min"]       = df.rev_Mean / (df.mou_Mean + EPS)
    df["rev_per_call"]      = df.rev_Mean / (df.complete_Mean + EPS)
    df["min_per_call"]      = df.mou_Mean / (df.complete_Mean + EPS)
    df["care_per_month"]    = df.custcare_Mean / (df.months + EPS)
    df["care_share"]        = df.cc_mou_Mean / (df.mou_Mean + EPS)
    df["fail_rate"]         = (df.drop_blk_Mean + df.blck_vce_Mean + df.blck_dat_Mean) / (df.attempt_Mean + EPS)
    df["drop_rate"]         = (df.drop_vce_Mean + df.drop_dat_Mean) / (df.attempt_Mean + EPS)
    df["unan_rate"]         = (df.unan_vce_Mean + df.unan_dat_Mean) / (df.attempt_Mean + EPS)
    df["overage_share"]     = df.ovrrev_Mean / (df.rev_Mean + EPS)
    df["roam_share"]        = df.roam_Mean / (df.complete_Mean + EPS)
    df["data_share"]        = df.mou_cdat_Mean / (df.mou_Mean + EPS)
    df["hnd_per_tenure"]    = df.hnd_price / (df.avgrev + EPS)
    df["rev_vs_tenure_avg"] = df.rev_Mean / (df.avgrev + EPS)
    df["mou_vs_tenure_avg"] = df.mou_Mean / (df.avgmou + EPS)
    df["mrc_share"]         = df.totmrc_Mean / (df.rev_Mean + EPS)
    df["equip_value_ratio"] = df.hnd_price / (df.eqpdays + EPS)
    df["hh_load"]           = df.actvsubs / (df.uniqsubs + EPS)
    return df.replace([np.inf, -np.inf], np.nan), y

X, y = build(df)
print("Feature matrix:", X.shape)
""")

md("""
## 5. Model

Two models on identical features: logistic regression as an interpretable benchmark, and XGBoost as the main model. Both are evaluated with 5-fold stratified cross-validation, and every downstream figure uses the out-of-fold predictions so no customer is scored by a model that saw them.
""")

co("""
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)

xgb = XGBClassifier(n_estimators=311, learning_rate=0.04, max_depth=5, subsample=0.8,
                    colsample_bytree=0.8, min_child_weight=5, reg_lambda=1.0,
                    eval_metric="auc", random_state=SEED, n_jobs=-1, tree_method="hist")
lr = Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler()),
               ("m", LogisticRegression(max_iter=2000))])

p_xgb = cross_val_predict(xgb, X, y, cv=cv, method="predict_proba", n_jobs=5)[:, 1]
p_lr  = cross_val_predict(lr,  X, y, cv=cv, method="predict_proba", n_jobs=5)[:, 1]

folds = [roc_auc_score(y[te], p_xgb[te]) for _, te in cv.split(X, y)]
print(f"XGBoost  ROC-AUC {np.mean(folds):.4f}  (fold sd {np.std(folds):.4f})")
print(f"LogReg   ROC-AUC {roc_auc_score(y, p_lr):.4f}")
print(f"Accuracy {accuracy_score(y, (p_xgb >= .5).astype(int)):.4f}   vs baseline {max(y.mean(), 1-y.mean()):.4f}")
print(f"Brier    {brier_score_loss(y, p_xgb):.4f}")
""")

md("Sanity check: with shuffled labels the same pipeline must collapse to 0.50. If it does not, something is leaking.")
co("""
ysh = pd.Series(np.random.default_rng(0).permutation(y.values))
p_sh = cross_val_predict(XGBClassifier(n_estimators=150, learning_rate=.05, max_depth=5,
         eval_metric="auc", n_jobs=-1, tree_method="hist"),
         X, ysh, cv=StratifiedKFold(3, shuffle=True, random_state=0), method="predict_proba")[:, 1]
print(f"Shuffled-label AUC {roc_auc_score(ysh, p_sh):.4f}  (expected ~0.50)")
""")

md("### 5.1 Lift — the metric that matters for a call list\nAUC describes ranking across all thresholds. The retention team only works a fixed number of accounts, so what matters is how much churn is concentrated at the top.")
co("""
d = pd.DataFrame({"p": p_xgb, "y": y.values, "rev": df.rev_Mean.fillna(df.rev_Mean.median()).values})
d = d.sort_values("p", ascending=False).reset_index(drop=True)
base = d.y.mean(); n = len(d)

rows = []
for k in [.05, .10, .20, .30, .50]:
    t = d.iloc[:int(n * k)]
    rows.append(dict(top=f"{k:.0%}", customers=len(t), churn_rate=round(t.y.mean(), 3),
                     lift=round(t.y.mean() / base, 2), churners_captured=round(t.y.sum() / d.y.sum(), 3)))
print(pd.DataFrame(rows).to_string(index=False))

xs = np.arange(1, 101)
ys = [d.y.values[:int(n * x / 100)].sum() / d.y.sum() for x in xs]
fig, ax = plt.subplots(figsize=(6.5, 3.4))
ax.plot(xs, ys, color="#0F7B6C", lw=2.5, label="Model ranking")
ax.plot([0, 100], [0, 1], color="#6B7A8F", ls="--", lw=1.2, label="Random contact")
ax.set_xlabel("% of base contacted"); ax.set_ylabel("% of churners reached")
ax.set_title("Cumulative gains"); ax.legend(loc="lower right"); plt.show()
""")

md("### 5.2 Which signals matter")
co("""
xgb.fit(X, y)
imp = pd.Series(xgb.feature_importances_, index=X.columns).sort_values(ascending=False).head(12)

fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.barh(range(len(imp))[::-1], imp.values, color="#0F7B6C")
ax.set_yticks(range(len(imp))[::-1]); ax.set_yticklabels(imp.index, fontsize=8)
ax.set_xlabel("relative importance (share of splits)")
ax.set_title("Top 12 features"); plt.show()
print(imp.round(4).to_string())
""")

md("""
## 6. From scores to a decision

A probability is not a recommendation. The business question is **which customers to contact, at what cost, for what expected return**.

The key finding: the customers most likely to churn are *not* the most valuable ones. Ranking by risk alone wastes budget, so we rank by **risk × revenue**.
""")

co("""
SAVE, COST, HORIZON = 0.20, 25, 12
d["rev"] = d.rev.clip(upper=d.rev.quantile(.99))   # winsorise the top 1%
k = int(n * .20)

def evaluate(order):
    s = d.nlargest(k, order)
    saved = s.y.sum() * SAVE
    gross = saved * s.rev.mean() * HORIZON
    return dict(churners=int(s.y.sum()), saved=int(round(saved)), arpu=round(s.rev.mean(), 1),
                gross=round(gross), spend=k * COST, net=round(gross - k * COST))

d["value_at_risk"] = d.p * d.rev
random_ = dict(churners=int(k * base), saved=int(round(k * base * SAVE)))
random_["gross"] = round(random_["saved"] * d.rev.mean() * HORIZON)
random_["spend"] = k * COST; random_["net"] = random_["gross"] - random_["spend"]

res = pd.DataFrame({"random (no model)": random_,
                    "churn risk only": evaluate("p"),
                    "risk x revenue":  evaluate("value_at_risk")}).T
res["roi"] = (res.gross / res.spend).round(2)
res
""")

co("""
d["tier"] = pd.cut(d.p, [0, .40, .60, .75, 1.01], labels=["Low", "Watch", "High", "Critical"])
tiers = d.groupby("tier", observed=True).agg(customers=("y", "size"), churn_rate=("y", "mean"),
                                             arpu=("rev", "mean"))
tiers["revenue_at_risk"] = (tiers.customers * tiers.churn_rate * tiers.arpu * HORIZON).round(0)
tiers.round(3)
""")

md("""
## 7. Summary

| Finding | Evidence |
|---|---|
| Churn is balanced and expensive | 49.6% churn, $33.8M annual revenue at risk |
| Device and lifecycle signals dominate | handset age is the top feature; risk peaks at month 9-12 |
| The model ranks usefully | XGBoost ROC-AUC 0.69 vs 0.63 for logistic regression; 1.47x lift at the top 20% |
| Ranking by value beats ranking by risk | $3.12M saved vs $1.89M on identical spend |
| The programme pays for itself | $2.62M net on $500k spend at a 20% save rate |

**Limitations.** The churn level in this extract (49.6%) is far above published US carrier benchmarks (~1% a month postpaid), which indicates the sample is balanced for modelling. The transferable result is the *lift*, not the level. Save rate and contact cost are assumptions and are stress-tested in the deck's sensitivity grid.

**Next step.** A 90-day pilot on 20,000 accounts with a 10% hold-out, so the save rate is measured rather than assumed.
""")

nb["cells"]=C; nb["metadata"]={"kernelspec":{"name":"python3","display_name":"Python 3"},"language_info":{"name":"python"}}
nbf.write(nb,"out/Muktadi.ipynb")
print("cells",len(C))
