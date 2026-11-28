import json, pathlib
R=json.load(open("results.json")); E=json.load(open("results_econ.json"))
m,e,t=E["risk_value"],E["random"],E["tiers"]
F=lambda x: f"${x/1e6:.2f}M"

TAKES={
2:"<b>Decision:</b> approve a 90-day pilot &mdash; $500k in, $2.6M out, measured against a hold-out group.",
3:"<b>Saturated market, rising churn:</b> the next dollar of profit comes from keeping customers, not finding them.",
4:"<b>The size of the prize:</b> $33.8M of annual revenue is exposed, and none of it is concentrated in one segment to exclude.",
5:"<b>Both clocks are visible weeks ahead.</b> Upgrade timing and renewal timing are the two levers the company actually controls.",
6:"<b>Segment on device and engagement, not demographics.</b> The strongest signals are also the cheapest to read.",
7:"<b>One pipeline, refreshed monthly,</b> that outputs a call list &mdash; not a research project.",
8:"<b>AUC 0.69 is a moderate signal and we say so.</b> It is enough to prioritise a queue, not to predict any single customer.",
9:"<b>The signals that matter are the ones the company can change.</b> Importance without intervenability is trivia.",
10:"<b>Optimise for revenue saved per contact, not churners caught.</b> That single change lifts the return by 65%.",
11:"<b>Critical and High carry the money; Low is deliberately left alone.</b> The pilot tests the top 20,000 accounts.",
12:"<b>Even at half our assumed save rate the programme returns 2.1&times;.</b> The downside case is still profitable.",
13:"<b>Measure before scaling.</b> The control group turns a modelled estimate into an observed result.",
}
def S(body, cls="", page=None, src="", take=""):
    take=take or TAKES.get(page,"")
    pg=f'<span class="pg">{page:02d}</span>' if page else ""
    tk=f'<div class="take">{take}</div>' if take else ""
    return f'<section class="slide {cls}">{body}{tk}<div class="foot"><div class="src">{src}</div>{pg}</div></section>'

# 01 cover
s1=S(f'''<div class="kicker">Proof of Concept &middot; November 2026</div>
<h1>Company A loses half its base<br>every 60 days</h1>
<div class="rule"></div>
<div class="lead">A churn-intelligence programme that turns 100,000 customer records into a<br>retention list the team can call on Monday morning &mdash; and pays for itself in one quarter.</div>
<div style="margin-top:56px;font-size:13px;color:#7F93A6;line-height:1.7">
Muktadi &nbsp;|&nbsp; Data &amp; Analytics Consultant<br>
Prepared for the Executive Committee, Company A</div>''',"cover")

# 02 exec summary
s2=S(f'''<div class="kicker">Executive summary</div>
<h1 class="sm">We can stop roughly 2,300 defections a year for $500k</h1>
<div class="rule"></div>
<div class="two" style="margin-top:6px">
<div>
<ul>
<li><b>Churn is the largest controllable cost.</b> 49.6% of customers leave within 60 days, putting <b>{F(E['total_rev_at_risk'])}</b> of annual revenue at risk.</li>
<li><b>The drivers are physical, not demographic.</b> Handset age, lifecycle timing and device price predict churn; income and ethnicity do not.</li>
<li><b>A model can rank the base.</b> Gradient-boosted trees reach <b>ROC-AUC {R['cv_auc']:.2f}</b>; the top 20% carries <b>1.47&times;</b> the churn rate of the base.</li>
<li><b>Rank by value, not just risk.</b> Same budget, same headcount &mdash; <b>{F(m['gross'])}</b> saved instead of {F(e['gross'])}.</li>
</ul></div>
<div>
<div class="stat dark" style="margin-bottom:18px"><div class="n">{F(m['net'])}</div><div class="l">net 12-month value of the programme</div></div>
<div class="stats">
<div class="stat"><div class="n">{m['roi']:.1f}&times;</div><div class="l">return on spend</div></div>
<div class="stat"><div class="n">{m['saved']:,}</div><div class="l">customers retained</div></div>
</div>

</div></div>''',page=2,src="Source: Company A extract (n=100,000); model output and assumptions as stated on slide 12.")

# 03 market
s3=S(f'''<div class="kicker">Market context &middot; United States</div>
<h1 class="sm">The market is saturated &mdash; retention is the only growth lever left</h1>
<div class="rule"></div>
<div class="stats" style="margin-bottom:26px">
<div class="stat"><div class="n">579M</div><div class="l">wireless connections in the US &mdash; 1.7 per person</div></div>
<div class="stat"><div class="n">$224.9B</div><div class="l">annual wireless service revenue</div></div>
<div class="stat warn"><div class="n">+17&ndash;23<span style="font-size:22px">bp</span></div><div class="l">postpaid churn increase since Q1 2024, all three major carriers</div></div>
</div>
<div class="two">
<div><ul>
<li>Every additional subscriber must now be taken from a competitor. Gross adds are expensive; <b>net adds are close to zero</b> industry-wide.</li>
<li>Postpaid churn runs <b>0.95&ndash;1.02% a month</b>; prepaid runs <b>2.7&ndash;3.7%</b>. Churn is drifting upward even at the best operators.</li>
<li>Acquiring a customer costs <b>5&ndash;25&times;</b> what it costs to keep one, so a saved customer is worth more than a new one on day one.</li>
</ul></div>
<div style="background:#F4F6F9;padding:24px 26px">
<div class="kicker" style="margin-bottom:10px">Why this matters for Company A</div>
<p style="font-size:15.5px;line-height:1.55;color:#1B3A57">Company A's average revenue per user of <b>$58.68</b> sits almost exactly on the US postpaid-phone benchmark (AT&amp;T: $56.57). It competes in the segment where churn is most expensive and hardest to win back.</p>
<p style="font-size:15.5px;line-height:1.55;color:#1B3A57;margin-top:14px">In a saturated market, a one-point improvement in retention is worth more than a one-point gain in share.</p>
</div></div>''',page=3,src="Sources: [1] CTIA 2025 Annual Survey (2024 data); [2][3][4] AT&amp;T, Verizon, T-Mobile Q4 2025 results; [5] Recon Analytics, May 2026; [6] HBR/Bain retention research.")

# 04 problem
s4=S(f'''<div class="kicker">The problem in Company A's data</div>
<h1 class="sm">Half the base leaves &mdash; and the loss is not evenly spread</h1>
<div class="rule"></div>
<div class="body">
<div style="width:300px"><img src="../figures/f1_overview.png">
<div class="chartcap">Churn flag = customer left between 31 and 60 days after the observation date.</div></div>
<div class="col">
<div class="stats" style="margin-bottom:22px">
<div class="stat"><div class="n">100,000</div><div class="l">customers, 100 attributes each</div></div>
<div class="stat"><div class="n">$58.68</div><div class="l">mean monthly revenue per customer</div></div>
<div class="stat warn"><div class="n">{F(E['total_rev_at_risk'])}</div><div class="l">annual revenue at risk</div></div>
</div>
<ul>
<li><b>This is not a niche segment.</b> Churners are spread across every region, credit class and tenure band &mdash; there is no single "bad" customer profile to exclude.</li>
<li><b>Revenue at risk is measured, not assumed.</b> For each customer: churn probability &times; monthly revenue &times; 12.</li>
<li><b>The two biggest cost lines are already visible:</b> retention spend that arrives too late, and acquisition spend to replace customers who were never going to stay.</li>
</ul></div></div>''',page=4,src="Source: Company A extract, 100,000 rows; churn modelled at customer level.")

# 05 drivers 1
s5=S(f'''<div class="kicker">What the data says &middot; driver 1</div>
<h1 class="sm">Two clocks drive churn: phone age and time in service</h1>
<div class="rule"></div>
<div class="two">
<div><img src="../figures/f2_eqpdays.png">
<div class="chartcap">Churn rate by handset age. Customers on handsets older than two years churn at 58% vs 40% for new devices &mdash; an 18-point gap.</div></div>
<div><img src="../figures/f5_tenure.png">
<div class="chartcap">Churn rate by months in service. Risk peaks at 58% in month 9&ndash;12, then eases &mdash; the shape of an introductory offer expiring.</div></div>
</div>
''',page=5,src="Source: Company A extract. Churn rate within each bucket; base rate 49.6%.")

# 06 drivers 2
s6=S(f'''<div class="kicker">What the data says &middot; driver 2</div>
<h1 class="sm">Cheap devices, light usage and weak credit concentrate the risk</h1>
<div class="rule"></div>
<div class="two">
<div><img src="../figures/f3_price.png">
<div class="chartcap">Customers on the cheapest handsets churn at 57%, those on premium devices at 41%.</div></div>
<div><img src="../figures/f4_usage.png">
<div class="chartcap">Light users churn at 55%; heavy users at 46%. Engagement is a leading indicator.</div></div>
</div>
<div class="note" style="margin-top:14px;border-left:3px solid #C2410C;padding-left:12px">
<b>And credit class separates risk cleanly:</b> Class E churns at 40%, Class B at 52% &mdash; a 12-point spread that costs nothing to read from the billing system.</div>''',page=6,src="Source: Company A extract. Quintile medians shown; credit class groups with at least 1,500 customers.")

# 07 method
s7=S(f'''<div class="kicker">Approach</div>
<h1 class="sm">How the model works, in plain English</h1>
<div class="rule"></div>
<div class="flow">
<div class="step"><div class="i">STEP 1</div><div class="t">100 columns of behaviour</div><div class="d">Billing, usage, device, credit and tenure for every customer.</div></div>
<div class="step"><div class="i">STEP 2</div><div class="t">{R['n_features']} signals</div><div class="d">Raw fields plus ratios the business already understands: handset age vs tenure, usage trend, spend per minute.</div></div>
<div class="step"><div class="i">STEP 3</div><div class="t">Gradient-boosted trees</div><div class="d">XGBoost learns which combinations preceded a departure in the training half of the base.</div></div>
<div class="step"><div class="i">STEP 4</div><div class="t">A ranked call list</div><div class="d">Every customer gets a 0&ndash;100 risk score, multiplied by revenue to give value at risk.</div></div>
</div>
<div class="two" style="margin-top:34px">
<div><ul>
<li><b>Trained on 80%, tested on 20%</b> the model never saw, then repeated five times so the score is not an accident of one split.</li>
<li><b>Interpretable by design.</b> We report which signals move the score and in which direction, so the retention team can challenge it.</li>
</ul></div>
<div><ul>
<li><b>No black-box promises.</b> A customer with a two-year-old handset, falling usage and month-11 tenure scores high &mdash; and a human can see why.</li>
<li><b>Built to be re-run monthly</b> on the same pipeline, so the list refreshes as behaviour changes.</li>
</ul></div></div>''',page=7,src="Method: XGBoost classifier, 5-fold stratified cross-validation, out-of-fold predictions used for all reported figures.")

# 08 results
s8=S(f'''<div class="kicker">Model results</div>
<h1 class="sm">Model results: 1.47&times; lift over random targeting</h1>
<div class="rule"></div>
<div class="stats" style="margin-bottom:20px">
<div class="stat"><div class="n">{R['cv_auc']:.3f}</div><div class="l"><b>ROC-AUC</b> &mdash; 5-fold CV, &plusmn;{R['cv_sd']:.3f}</div></div>
<div class="stat"><div class="n">{R['acc']*100:.1f}%</div><div class="l"><b>Accuracy</b> vs 50.4% majority-class baseline</div></div>
<div class="stat"><div class="n">1.47&times;</div><div class="l"><b>Lift</b> &mdash; {R['lift'][2]['churn']*100:.1f}% churn in the top 20% vs 49.6% base</div></div>
</div>
<div class="two">
<div><img src="../figures/f7_gains.png"></div>
<div style="padding-top:6px">
<ul>
<li><b>Model:</b> XGBoost (gradient-boosted decision trees).</li>
<li><b>Primary metric:</b> ROC-AUC {R['cv_auc']:.3f} &mdash; measures ranking quality across all thresholds, which is what a call list needs.</li>
<li><b>Secondary:</b> accuracy {R['acc']*100:.1f}% vs a 50.4% baseline; Brier {R['brier']:.3f} shows the probabilities hold up, not just the order.</li>
<li><b>Benchmark:</b> logistic regression scores {R['lr_auc']:.3f} on the same features &mdash; the gain comes from interactions, not extra data.</li>
</ul></div></div>''',page=8,src="[7] XGBoost (Chen &amp; Guestrin, 2016); [10] lift and cumulative-gains evaluation. 600 rounds, depth 5, learning rate 0.04, early stopping; out-of-fold predictions across all 100,000 customers.")

# 09 importance
s9=S(f'''<div class="kicker">What the model found</div>
<h1 class="sm">Device and lifecycle signals dominate &mdash; demographics barely register</h1>
<div class="rule"></div>
<div class="two">
<div style="flex:1.15"><img src="../figures/f8_importance.png"></div>
<div style="flex:.85">
<ul>
<li><b>Handset age is the single strongest signal</b> &mdash; and the cheapest one to change. A device credit costs less than a lost customer.</li>
<li><b>Tenure, usage trend and refurbished devices</b> follow. All three are visible in the billing system before the customer calls to cancel.</li>
<li><b>Income, ethnicity and region sit near the bottom.</b> Churn here is about the product experience, not who the customer is.</li>
</ul>
<div class="note" style="margin-top:18px;background:#F4F6F9;padding:16px 18px">
<b>The test we applied:</b> a signal only becomes a recommendation if the company can act on it. Device age, upgrade eligibility and renewal timing pass. Tenure and credit class do not &mdash; they tell us <i>when</i> to look, not <i>what</i> to change.</div>
</div></div>''',page=9,src="Feature importance from the trained model; direction confirmed against churn-rate comparisons in slides 5&ndash;6.")

# 10 insight
s10=S(f'''<div class="kicker">The finding that changes the strategy</div>
<h1 class="sm">Chasing churn probability alone wastes the budget</h1>
<div class="rule"></div>
<div class="two">
<div style="flex:1.1"><img src="../figures/f9_strategy.png">
<div class="chartcap">Identical spend ($500k) and headcount (20,000 contacts). Only the ranking rule changes.</div></div>
<div style="flex:.9">
<ul>
<li><b>The customers most likely to leave are the least valuable.</b> The highest-risk tier averages $44 a month; the next tier down averages $58.</li>
<li><b>Ranking by risk alone</b> reaches 14,583 likely churners but saves only {F(E['risk_only']['gross'])} of revenue.</li>
<li><b>Ranking by risk &times; revenue</b> reaches fewer churners &mdash; 11,568 &mdash; yet saves <b>{F(m['gross'])}</b>, because each save is worth more.</li>
<li><b>That is a 65% improvement in return for the same operational effort.</b></li>
</ul>
<div class="note" style="margin-top:16px;border-left:3px solid #0F7B6C;padding-left:12px">
This is the difference between a churn model and a retention strategy. The model supplies the probability; the business supplies the value.</div>
</div></div>''',page=10,src="[8] Profit-driven churn targeting; [9] limits of risk-only targeting. Revenue winsorised at the 99th percentile to prevent a handful of extreme accounts driving the result.")

# 11 proposal
s11=S(f'''<div class="kicker">The proposal</div>
<h1 class="sm">A three-tier programme owned by the retention team</h1>
<div class="rule"></div>
<table>
<tr><th style="width:15%">Tier</th><th style="width:11%">Customers</th><th style="width:11%">Churn rate</th><th style="width:15%">Revenue at risk</th><th>Action</th><th style="width:10%">Cost / customer</th></tr>
<tr><td><span class="pill hot">Critical</span></td><td class="num">{t['Critical']['n']:,}</td><td class="num">{t['Critical']['rate']*100:.0f}%</td><td class="num">{F(t['Critical']['rev_at_risk'])}</td><td>Automated save offer plus handset credit at the next billing cycle</td><td class="num">$10</td></tr>
<tr class="hi"><td><span class="pill hot">High</span></td><td class="num">{t['High']['n']:,}</td><td class="num">{t['High']['rate']*100:.0f}%</td><td class="num">{F(t['High']['rev_at_risk'])}</td><td>Outbound call within 5 days; upgrade subsidy if the handset is over 18 months old</td><td class="num">$40</td></tr>
<tr><td><span class="pill">Watch</span></td><td class="num">{t['Watch']['n']:,}</td><td class="num">{t['Watch']['rate']*100:.0f}%</td><td class="num">{F(t['Watch']['rev_at_risk'])}</td><td>Lifecycle nudge at month 9, before the renewal cliff</td><td class="num">$2</td></tr>
<tr><td><span class="pill">Low</span></td><td class="num">{t['Low']['n']:,}</td><td class="num">{t['Low']['rate']*100:.0f}%</td><td class="num">{F(t['Low']['rev_at_risk'])}</td><td>No contact. Monitor only.</td><td class="num">&mdash;</td></tr>
</table>
<div class="two" style="margin-top:26px">
<div><ul>
<li><b>The pilot covers Critical plus the top of High</b> &mdash; 20,000 accounts, $500k, one quarter.</li>
<li><b>A 10% hold-out group gets no contact</b>, so the save rate is measured, not estimated.</li>
</ul></div>
<div><ul>
<li><b>Low tier is deliberately untouched.</b> Contacting everyone destroys the economics and annoys the customers most likely to stay.</li>
<li><b>Ownership:</b> retention operations runs the queue; analytics refreshes the scores monthly.</li>
</ul></div></div>''',page=11,src="[9] Tier design informed by evidence that high-risk targeting can be ineffective without value weighting. Tiers from out-of-fold scores: Low &lt;0.40, Watch 0.40&ndash;0.60, High 0.60&ndash;0.75, Critical &gt;0.75.")

# 12 financials
s12=S(f'''<div class="kicker">Financial impact</div>
<h1 class="sm">The programme returns {F(m['net'])} net in year one</h1>
<div class="rule"></div>
<div class="two">
<div style="flex:.95">
<table>
<tr><th>Line</th><th class="num">Value</th></tr>
<tr><td>Customers contacted</td><td class="num">20,000</td></tr>
<tr><td>Expected churners in that list</td><td class="num">{m['churners']:,}</td></tr>
<tr><td>Saved at a 20% save rate</td><td class="num">{m['saved']:,}</td></tr>
<tr><td>Revenue saved, 12 months</td><td class="num">{F(m['gross'])}</td></tr>
<tr><td>Programme cost</td><td class="num">(${m['spend']/1e3:.0f}k)</td></tr>
<tr class="hi"><td>Net value</td><td class="num">{F(m['net'])}</td></tr>
<tr class="hi"><td>Return on spend</td><td class="num">{m['roi']:.1f}&times;</td></tr>
</table>
<div class="note" style="margin-top:16px;line-height:1.5">
<b>Assumptions, stated plainly:</b> 20% of contacted churners accept the offer and stay; $25 average cost per contact; 12-month horizon; ARPU $58.68 from the client's own billing data. A 10% save rate still returns 2.1&times;.</div>
</div>
<div style="flex:1.05"><img src="../figures/f10_sensitivity.png">
<div class="chartcap">Net value across save rates and contact costs. The programme stays profitable well below our base assumption.</div>
<div class="note" style="margin-top:10px">Churn in this extract is balanced for modelling (49.6%). The transferable finding is the <b>1.47&times; lift</b>, which scales with whatever churn rate Company A measures on its live base.</div>
</div></div>''',page=12,src="All figures in USD. [8][9] Save-rate assumptions benchmarked against published retention-campaign evidence; grid recomputed at $500k spend and 20,000 contacts.")

# 13 roadmap
s13=S(f'''<div class="kicker">Next steps</div>
<h1 class="sm">A 90-day pilot that proves the number before it scales</h1>
<div class="rule"></div>
<div class="flow">
<div class="step"><div class="i">WEEKS 1&ndash;2</div><div class="t">Wire the pipeline</div><div class="d">Refresh the score monthly from billing and usage. Agree the offer menu and the hold-out design with retention ops.</div></div>
<div class="step"><div class="i">WEEKS 3&ndash;8</div><div class="t">Run Critical and High</div><div class="d">20,000 contacts, 10% held back. Scripts, device credits and renewal calls go live.</div></div>
<div class="step"><div class="i">WEEKS 9&ndash;12</div><div class="t">Measure and decide</div><div class="d">Compare save rate and revenue against the control group. Recalibrate the threshold, then scale to Watch.</div></div>
</div>
<div class="two" style="margin-top:36px">
<div><div class="kicker" style="margin-bottom:10px">Risks and how we handle them</div>
<ul>
<li><b>Offer cannibalisation.</b> The hold-out group measures it directly; we only keep offers that beat no-contact.</li>
<li><b>Model drift.</b> Monthly re-training, with AUC and lift tracked on a rolling window.</li>
</ul></div>
<div><div class="kicker" style="margin-bottom:10px">What success looks like</div>
<ul>
<li><b>Save rate at or above 15%</b> in the contacted group, measured against control.</li>
<li><b>Return of at least 3&times;</b> on programme spend before scaling to the full base.</li>
</ul></div></div>
<div style="margin-top:30px;background:#10233A;color:#fff;padding:18px 24px;display:flex;gap:40px;align-items:center">
<div style="font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#7FA8A2;font-weight:700;min-width:110px">What we need</div>
<div style="font-size:15px;line-height:1.5">$500k programme budget &nbsp;&middot;&nbsp; one analyst for 90 days &nbsp;&middot;&nbsp; retention-ops time for 20,000 contacts &nbsp;&middot;&nbsp; a named executive sponsor</div>
</div>''',page=13)

# 14 references
refs=[("CTIA","2025 Annual Survey Highlights: 579M US wireless connections, $224.9B service revenue, 2024 data","https://www.ctia.org/news/2025-annual-survey-highlights"),
("AT&amp;T","Q4 and full-year 2025 results: postpaid phone churn 0.98%, prepaid churn 2.89%, postpaid phone ARPU $56.57","https://investors.att.com/"),
("Verizon","Q4 2025 financial and operating statistics: postpaid phone churn 0.95%, prepaid churn 3.73%, prepaid ARPU $32.90","https://www.verizon.com/about/investors/"),
("T-Mobile","Q4 2025 results: postpaid phone churn 1.02%, prepaid churn 2.76%","https://investor.t-mobile.com/"),
("Recon Analytics","Promises Versus Prices: postpaid churn rose 17&ndash;23 basis points across AT&amp;T, Verizon and T-Mobile, Q1 2024 to Q4 2025","https://www.reconanalytics.com/promises-versus-prices-five-carriers-one-question/"),
("Gallo, A. (HBR)","The Value of Keeping the Right Customers: acquisition costs 5&ndash;25&times; retention; 5% retention lift raises profit 25&ndash;95%","https://hbr.org/2014/10/the-value-of-keeping-the-right-customers"),
("Chen, T. &amp; Guestrin, C.","XGBoost: A Scalable Tree Boosting System, KDD 2016","https://arxiv.org/abs/1603.02754"),
("Verbeke, W. et al.","New insights into churn prediction in the telecommunication sector: a profit driven data mining approach, EJOR 218(1)","https://doi.org/10.1016/j.ejor.2011.09.031"),
("Ascarza, E.","Retention futility: targeting high-risk customers might be ineffective, Journal of Marketing Research 55(1), 2018","https://doi.org/10.1509/jmr.16.0163"),
("Provost, F. &amp; Fawcett, T.","Data Science for Business, O'Reilly, 2013 &mdash; lift and cumulative gains evaluation","https://www.oreilly.com/library/view/data-science-for/9781449374273/"),
]
li="".join(f'<li data-n="{i+1}.">{a}. <i>{b}</i>. {c}</li>' for i,(a,b,c) in enumerate(refs))
s14=S(f'''<div class="kicker">References</div>
<h1 class="sm">Sources</h1>
<div class="rule"></div>
<ul class="refs" style="columns:1;column-gap:40px">{li}</ul>
<div class="note" style="margin-top:14px">Analysis, figures and model were produced by the author from the Company A extract. Generative AI was used for drafting and code review; the prompt history is supplied with the submission.</div>''',page=14)

html=f'''<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="style.css"></head><body>
{s1}{s2}{s3}{s4}{s5}{s6}{s7}{s8}{s9}{s10}{s11}{s12}{s13}{s14}
</body></html>'''
pathlib.Path("deck/slides.html").write_text(html)
print("slides", html.count("<section"), "chars", len(html))
