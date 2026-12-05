"""Compare experimental and observational treatment-effect estimates transparently."""
from pathlib import Path
import os
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache/matplotlib'))
import json
import sqlite3
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fetch_data import fetch

COVARIATES = ['age','education','black','hispanic','married','nodegree','re74','re75']


def design(df):
    # Fixed scaling constants avoid learning preprocessing on held-out rows.
    x = df[COVARIATES].copy().astype(float)
    x['age'] = (x.age - 30) / 10
    x['education'] = (x.education - 10) / 4
    for k in ['re74', 're75']:
        x[k] = np.log1p(x[k]) / 10
        x[k + '_zero'] = (df[k] == 0).astype(float)
    x['age_squared'] = x.age**2
    return sm.add_constant(x, has_constant='add').to_numpy()


def crossfit(df, seed=19):
    t = df.treat.to_numpy().astype(int)
    y = df.re78.to_numpy().astype(float)
    x = design(df)
    e, m0 = np.zeros(len(df)), np.zeros(len(df))
    folds = np.zeros(len(df), dtype=int)
    rng = np.random.default_rng(seed)
    for arm in [0, 1]:
        indices = np.flatnonzero(t == arm)
        rng.shuffle(indices)
        folds[indices] = np.arange(len(indices)) % 5
    for fold in range(5):
        train, test = folds != fold, folds == fold
        prop = sm.GLM(t[train], x[train], family=sm.families.Binomial()).fit()
        control = train & (t == 0)
        outcome = sm.OLS(y[control], x[control]).fit()
        e[test], m0[test] = prop.predict(x[test]), outcome.predict(x[test])
    if not np.isfinite(e).all() or not np.isfinite(m0).all():
        raise ValueError('Non-finite nuisance estimate')
    return e, m0


def dr_att(y, t, e, m0, clip=.01):
    """Cross-fitted ATT score; clipping introduces possible bias, reported separately."""
    e = np.clip(e, clip, 1-clip)
    odds = e / (1-e)
    p = np.mean(t)
    score = t * (y-m0) - (1-t)*odds*(y-m0)
    estimate = np.mean(score) / p
    influence = (score-t*estimate) / p
    se = np.std(influence, ddof=1)/np.sqrt(len(y))
    return float(estimate), float(se)


def balance(df, e):
    treated = df.treat.to_numpy() == 1
    w = e[~treated] / (1-e[~treated])
    rows = []
    for name in COVARIATES:
        a, b = df.loc[treated,name].to_numpy(), df.loc[~treated,name].to_numpy()
        scale = np.sqrt((a.var(ddof=1)+b.var(ddof=1))/2)
        rows.append(dict(covariate=name, before=(a.mean()-b.mean())/scale,
                         after=(a.mean()-np.average(b, weights=w))/scale))
    return pd.DataFrame(rows)


def main():
    fetch()
    out = ROOT/'reports'
    exp = pd.read_stata(ROOT/'data/raw/nsw_dw.dta').drop(columns='data_id').astype(float)
    psid = pd.read_stata(ROOT/'data/raw/psid_controls.dta').drop(columns='data_id').astype(float)
    assert len(exp)==445 and exp.treat.sum()==185 and len(psid)==2490
    assert exp.notna().all().all() and psid.notna().all().all()
    obs = pd.concat([exp[exp.treat==1], psid], ignore_index=True)
    a, b = exp.loc[exp.treat==1,'re78'], exp.loc[exp.treat==0,'re78']
    benchmark = float(a.mean()-b.mean())
    benchmark_se = float(np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b)))
    y, t = obs.re78.to_numpy(), obs.treat.to_numpy()
    raw_e, m0 = crossfit(obs)
    e = np.clip(raw_e,.01,.99)
    w = e[t==0]/(1-e[t==0])
    naive = float(y[t==1].mean()-y[t==0].mean())
    naive_se = float(np.sqrt(y[t==1].var(ddof=1)/sum(t==1)+y[t==0].var(ddof=1)/sum(t==0)))
    ipw = float(y[t==1].mean()-np.average(y[t==0],weights=w))
    dr, dr_se = dr_att(y,t,raw_e,m0)
    rows = [dict(method='Randomized benchmark',estimate=benchmark,se=benchmark_se),
            dict(method='Naive observational',estimate=naive,se=naive_se),
            dict(method='ATT propensity weighting',estimate=ipw,se=None),
            dict(method='Cross-fitted DR ATT',estimate=dr,se=dr_se)]
    results = pd.DataFrame(rows)
    results['lower95'] = results.estimate-1.96*results.se
    results['upper95'] = results.estimate+1.96*results.se
    results['distance_from_benchmark'] = results.estimate-benchmark
    results.to_csv(out/'effects.csv', index=False)
    bal = balance(obs,e); bal.to_csv(out/'balance.csv',index=False)
    sensitivity = []
    for c in [.005,.01,.025,.05]:
        estimate,se = dr_att(y,t,raw_e,m0,c)
        sensitivity.append(dict(clip=c,estimate=estimate,lower95=estimate-1.96*se,upper95=estimate+1.96*se))
    pd.DataFrame(sensitivity).to_csv(out/'clipping_sensitivity.csv', index=False)
    # A deliberately falsifiable pre-treatment placebo. Refit nuisance models
    # excluding BOTH 1974 earnings features, then use re74 as the placebo outcome.
    placebo_df = obs.copy()
    placebo_df['re78'] = placebo_df.re74
    placebo_df['re74'] = 0.0
    pe, pm = crossfit(placebo_df)
    placebo, placebo_se = dr_att(placebo_df.re78.to_numpy(),t,pe,pm)
    diag = dict(experimental_rows=len(exp),observational_rows=len(obs),
                experimental_difference=benchmark,naive_observational=naive,dr_att=dr,
                control_effective_sample_size=float(w.sum()**2/np.square(w).sum()),
                propensity_clip_fraction=float(np.mean(raw_e!=e)),
                treated_outside_control_empirical_range=float(np.mean((raw_e[t==1]<raw_e[t==0].min()) | (raw_e[t==1]>raw_e[t==0].max()))),
                max_abs_smd_before=float(bal.before.abs().max()),max_abs_smd_after=float(bal.after.abs().max()),
                pretreatment_placebo=placebo,placebo_lower95=placebo-1.96*placebo_se,placebo_upper95=placebo+1.96*placebo_se)
    (out/'diagnostics.json').write_text(json.dumps(diag,indent=2)+'\n')
    with sqlite3.connect(out/'analysis.sqlite') as db:
        exp.assign(sample='experiment').to_sql('participants',db,index=False,if_exists='replace')
        obs.assign(sample='observational').to_sql('participants',db,index=False,if_exists='append')
        db.executescript((ROOT/'sql/cohorts.sql').read_text())
        pd.read_sql('SELECT * FROM cohort_summary',db).to_csv(out/'cohort_summary.csv',index=False)
    fig, axes = plt.subplots(1,2,figsize=(12,4))
    for i,row in results.iterrows():
        axes[0].plot(row.estimate,i,'o',color='#2c7a7b')
        if pd.notna(row.se): axes[0].plot([row.lower95,row.upper95],[i,i],color='#2c7a7b')
    axes[0].axvline(benchmark,color='#c05621',ls='--')
    axes[0].set(yticks=range(len(results)),yticklabels=results.method,title='1978 earnings effect estimates',xlabel='Historical dollars; pointwise 95% CI where available')
    bins=np.linspace(0,1,26)
    axes[1].hist(raw_e[t==0],bins=bins,density=True,alpha=.5,label='PSID controls')
    axes[1].hist(raw_e[t==1],bins=bins,density=True,alpha=.5,label='NSW treated')
    axes[1].set(title='Out-of-fold propensity overlap',xlabel='Estimated treatment probability',ylabel='Density')
    axes[1].legend(); fig.tight_layout(); fig.savefig(out/'causal_diagnostics.png',dpi=160);plt.close(fig)
    (out/'decision_memo.md').write_text(f'''# Causal evidence decision memo

**Decision:** Do not use the observational estimate alone to greenlight a strategy. Prefer a randomized rollout; use this benchmark to audit the evidence available when randomization is absent.

## What changed when the comparison group changed?

The NSW randomized subset has 185 treated and 260 control participants. Its mean earnings difference is ${benchmark:,.0f} (approximate 95% CI ${benchmark-1.96*benchmark_se:,.0f} to ${benchmark+1.96*benchmark_se:,.0f}). Replacing the experimental controls with 2,490 PSID controls gives a naive difference of ${naive:,.0f}. Cross-fitted doubly robust ATT is ${dr:,.0f} (approximate 95% CI ${dr-1.96*dr_se:,.0f} to ${dr+1.96*dr_se:,.0f}). These are estimates from historical earnings data, not product or revenue lift.

## Identification and estimator

Target estimand: ATT among the 185 NSW treated participants, in historical 1978 earnings dollars. Observational identification requires consistency, no interference, conditional exchangeability given the measured pre-treatment covariates, and control support for treated profiles. Conditional exchangeability cannot be verified. The experimental mean difference is an uncertain randomized benchmark, not known individual ground truth; we do not test differences between estimates because they share treated participants.

A logistic propensity model and a control-only linear outcome model use five stratified folds. Earnings covariates use log1p and zero flags; age has a quadratic term. Each row receives nuisance predictions from other folds. ATT uses treated residuals minus odds-weighted control residuals, divided by treated count. The influence-score CI is asymptotic and relies on nuisance regularity; the small treated sample and overlap problems can make it unreliable. Propensity clipping at 0.01/0.99 stabilizes weights but can bias the original ATT and weaken double-robustness guarantees. Four clipping thresholds are reported as a stability diagnostic, not a hidden-confounding sensitivity bound. IPW is a normalized ATT comparison; its interval is intentionally omitted rather than treating fitted weights as fixed.

## Diagnostics and limits

Control weight effective sample size is {diag['control_effective_sample_size']:.1f} out of 2,490; maximum absolute standardized covariate imbalance moves from {diag['max_abs_smd_before']:.2f} to {diag['max_abs_smd_after']:.2f}. {diag['propensity_clip_fraction']:.1%} of scores need clipping. Reweighting does not establish exchangeability.

A separate pre-treatment 1974-earnings placebo refits nuisance models after removing 1974 earnings and its zero indicator. The placebo estimate is ${placebo:,.0f} (95% CI ${placebo-1.96*placebo_se:,.0f} to ${placebo+1.96*placebo_se:,.0f}). A nonzero placebo is evidence against the reduced adjustment design; a null placebo would not establish identification. This is a falsification diagnostic, not a substitute for unobserved-confounding analysis.

For a product launch, define eligibility and treatment timing, map a causal graph, capture pre-treatment behavior, audit common support, and run a randomized holdout where possible. No difference-in-differences claim is made: these data do not supply a defensible product rollout panel or parallel-trends design.
''')
    print(json.dumps(diag,indent=2))

if __name__ == '__main__':
    main()
