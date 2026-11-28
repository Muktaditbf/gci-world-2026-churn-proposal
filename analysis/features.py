import pandas as pd, numpy as np
EPS=1e-6
def build(df):
    df=df.copy()
    if "Customer_ID" in df: df=df.drop(columns=["Customer_ID"])
    y=df.pop("churn").astype(int) if "churn" in df else None
    obj=df.select_dtypes(include="object").columns.tolist()
    for o in obj: df[o]=pd.factorize(df[o].astype(str))[0]
    df.loc[df[obj].lt(0).any(axis=1),obj]=np.nan
    for c in [c for c in df.columns if df[c].isna().mean()>0.05]: df[f"{c}_na"]=df[c].isna().astype(int)
    df["eqp_ratio"]=df.eqpdays/(df.months*30+EPS)
    df["eqp_per_handset"]=df.eqpdays/(df.phones+EPS)
    df["use_trend_3v6"]=df.avg3mou/(df.avg6mou+EPS)
    df["rev_trend_3v6"]=df.avg3rev/(df.avg6rev+EPS)
    df["qty_trend_3v6"]=df.avg3qty/(df.avg6qty+EPS)
    df["rev_per_min"]=df.rev_Mean/(df.mou_Mean+EPS)
    df["rev_per_call"]=df.rev_Mean/(df.complete_Mean+EPS)
    df["min_per_call"]=df.mou_Mean/(df.complete_Mean+EPS)
    df["care_per_month"]=df.custcare_Mean/(df.months+EPS)
    df["care_share"]=df.cc_mou_Mean/(df.mou_Mean+EPS)
    df["fail_rate"]=(df.drop_blk_Mean+df.blck_vce_Mean+df.blck_dat_Mean)/(df.attempt_Mean+EPS)
    df["drop_rate"]=(df.drop_vce_Mean+df.drop_dat_Mean)/(df.attempt_Mean+EPS)
    df["unan_rate"]=(df.unan_vce_Mean+df.unan_dat_Mean)/(df.attempt_Mean+EPS)
    df["overage_share"]=df.ovrrev_Mean/(df.rev_Mean+EPS)
    df["roam_share"]=df.roam_Mean/(df.complete_Mean+EPS)
    df["data_share"]=df.mou_cdat_Mean/(df.mou_Mean+EPS)
    df["hnd_per_tenure"]=df.hnd_price/(df.avgrev+EPS)
    df["rev_vs_tenure_avg"]=df.rev_Mean/(df.avgrev+EPS)
    df["mou_vs_tenure_avg"]=df.mou_Mean/(df.avgmou+EPS)
    df["mrc_share"]=df.totmrc_Mean/(df.rev_Mean+EPS)
    df["equip_value_ratio"]=df.hnd_price/(df.eqpdays+EPS)
    df["hh_load"]=df.actvsubs/(df.uniqsubs+EPS)
    return df.replace([np.inf,-np.inf],np.nan),y

LABELS={"eqpdays":"Handset age","months":"Tenure","tenure_yrs":"Tenure (years)",
 "refurb_new":"Refurbished handset","hnd_price":"Handset price","mou_vs_tenure_avg":"Usage vs own average",
 "change_mou":"Change in minutes used","mrc_share":"Fixed share of bill","care_per_month":"Care calls per month",
 "crclscod":"Credit class","asl_flag":"Spending-limit flag","overage_share":"Overage dependence",
 "hnd_webcap":"Handset web capability","hh_load":"Lines per household","eqp_ratio":"Handset age vs tenure",
 "mou_Mean":"Minutes of use","totmrc_Mean":"Recurring charge","rev_Mean":"Monthly revenue",
 "adjqty":"Lifetime calls","models":"Models owned","mou_Mean":"Minutes of use","area":"Region",
 "dualband":"Dual-band handset","ethnic":"Ethnicity code","complete_Mean":"Completed calls",
 "change_rev":"Change in revenue","drop_rate":"Call drop rate","fail_rate":"Blocked/dropped rate",
 "income":"Income","lor":"Length of residence","hnd_per_tenure":"Handset price vs revenue",
 "ovrmou_Mean":"Overage minutes","use_trend_3v6":"Usage trend (3m vs 6m)","rev_per_min":"Revenue per minute",
 "avg6mou":"6-month avg minutes","avg3rev":"3-month avg revenue","prizm_social_one":"Social segment",
 "new_cell":"New to cell","eqp_per_handset":"Handset age per device","rev_trend_3v6":"Revenue trend (3m vs 6m)",
 "qty_trend_3v6":"Call-volume trend","care_share":"Care minutes share","data_share":"Data share of usage",
 "roam_share":"Roaming share","unan_rate":"Unanswered rate","rev_vs_tenure_avg":"Revenue vs own average",
 "equip_value_ratio":"Device value vs age","cc_mou_Mean":"Care-call minutes","custcare_Mean":"Care calls",
 "totmrc_Mean":"Recurring charge","attempt_Mean":"Attempted calls","refurb_new":"Refurbished handset"}
def nice(f):
    if f.endswith("_na"):
        return LABELS.get(f[:-3], f[:-3].replace("_"," ").title())+" (missing)"
    return LABELS.get(f, f.replace("_"," ").title())
