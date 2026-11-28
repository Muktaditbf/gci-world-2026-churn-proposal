# Company A Churn Intelligence: a Machine-Learning Business Proposal

**GCI World 2026 · Final Assignment** · Matsuo Lab, The University of Tokyo
**Author:** Muktadi

A proof-of-concept (PoC) consulting proposal for a telecom provider ("Company A"). It uses a customer churn model to decide **which customers a retention team should contact, and what that is worth in dollars**.

- Slides (14 slides, PDF): [`slides/churn-proposal-slides.pdf`](slides/churn-proposal-slides.pdf)
- Notebook (reproduces every number): [`notebook/churn_poc.ipynb`](notebook/churn_poc.ipynb)
- References: [`REFERENCES.txt`](REFERENCES.txt)

## What the assignment asked for

I play a new associate at an IT consulting firm. The sales team won a PoC with a company that has a large dataset but little in-house ML expertise. The job:

1. Run EDA and build at least one machine-learning model on the data.
2. Use external sources and market analysis to define the client's core business problem.
3. Write a **data-driven, ML-based business proposal** with quantified impact (revenue lift, cost saving, risk reduction).
4. Deliver it as a presentation of up to 15 slides that executives without ML knowledge can follow.

The grading requirements were: a business proposal (not a technical report), grounded in real EDA, with a named model, metric and score on the slide, insights that feed the proposal, cited external sources, several visualisations, and a consistent logic from analysis to proposal. The brief is in [`assignment-brief/`](assignment-brief).

## Dataset

Public data supplied with the course: historical records of an anonymous US telecom provider, in [`Final Assignment/telecom/`](Final%20Assignment/telecom).

| File | Content |
|---|---|
| `Client.csv` | account and household attributes (handset, credit class, demographics) |
| `Record.csv` | usage history and the `churn` label |

Together: 100,000 customers, one row each, joined on `Customer_ID`, about 100 columns. `churn` means the customer left 31-60 days after the observation date. Column definitions are in [`assignment-brief/Dataset-Overview.docx`](assignment-brief/Dataset-Overview.docx).

## My approach

**Problem.** Reduce avoidable churn among customers whose revenue is worth protecting. The ML task is binary classification: will this customer churn in the next 31-60 days? A missed churner costs about a year of revenue (about $700), and a wasted retention contact costs about $25. So the model is judged on how well it ranks customers, not on raw accuracy.

**EDA findings**
- Churn is almost balanced (49.6%), so a do-nothing model scores 50.4%.
- Handset age is the strongest signal.
- Risk peaks at months 9-12 of tenure, which fits an introductory offer ending.
- The riskiest customers are *not* the most valuable ones.

**Features.** 145 features: ratios and trends the business already understands (usage vs the customer's own average, overage dependence, fixed share of the bill) plus missing-value flags.

**Models** (5-fold stratified cross-validation, all downstream numbers use out-of-fold predictions):

| Model | ROC-AUC |
|---|---|
| Logistic regression (benchmark) | 0.626 |
| **XGBoost (main model)** | **0.694** (±0.003) |

Accuracy is 63.8% against a 50.4% baseline. The top 20% of customers by score churn at 72.8%, a **1.47x lift**. A shuffled-label check collapses to 0.50, so there is no leakage.

**Business result** (20,000 accounts contacted, $25 per contact, 20% save rate, 12-month horizon, $500k spend):

| Who we contact | Revenue saved | Net gain | ROI |
|---|---|---|---|
| Random customers | $1.37M | $0.87M | 1.75x |
| Highest churn risk | $1.88M | $1.38M | 2.76x |
| **Highest risk x revenue** | **$3.12M** | **$2.62M** | **5.24x** |

About $33.8M of annual revenue is at risk in total. Ranking by risk times value beats ranking by risk alone on the same budget.

**Recommendation.** A 90-day pilot on 20,000 accounts with a 10% hold-out group, so the save rate is measured rather than assumed.

**Limitations.** The 49.6% churn level is far above published carrier benchmarks (about 1% a month for postpaid), so the sample is evidently balanced for modelling. The transferable result is the *lift*, not the level. Save rate and contact cost are assumptions, stress-tested in a sensitivity grid in the deck.

## Repository layout

```
slides/        final presentation (PDF)
notebook/      executed, reproducible notebook
analysis/      step-by-step scripts used to build the analysis and figures
deck/          HTML/CSS source of the slides
figures/       charts used in the deck
results/       model and economics outputs (JSON)
assignment-brief/   original assignment README and dataset description
Final Assignment/   course dataset (telecom/) and tutorial notebook
REFERENCES.txt      10 cited sources
```

## Reproduce

```bash
pip install pandas numpy scikit-learn xgboost matplotlib jupyter
jupyter notebook notebook/churn_poc.ipynb   # run from the repo root; takes about 2 minutes
```

## References and AI use

Sources (CTIA, AT&T, Verizon, T-Mobile, Recon Analytics, HBR, XGBoost paper and others) are listed in [`REFERENCES.txt`](REFERENCES.txt). AI assistance was used for drafting, code review and slide layout. The analysis, model, figures and conclusions were produced and verified by the author on the course dataset.
