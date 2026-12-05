# Causal evidence decision memo

**Decision:** Do not use the observational estimate alone to greenlight a strategy. Prefer a randomized rollout; use this benchmark to audit the evidence available when randomization is absent.

## What changed when the comparison group changed?

The NSW randomized subset has 185 treated and 260 control participants. Its mean earnings difference is $1,794 (approximate 95% CI $479 to $3,109). Replacing the experimental controls with 2,490 PSID controls gives a naive difference of $-15,205. Cross-fitted doubly robust ATT is $-24,541 (approximate 95% CI $-55,963 to $6,881). These are estimates from historical earnings data, not product or revenue lift.

## Identification and estimator

Target estimand: ATT among the 185 NSW treated participants, in historical 1978 earnings dollars. Observational identification requires consistency, no interference, conditional exchangeability given the measured pre-treatment covariates, and control support for treated profiles. Conditional exchangeability cannot be verified. The experimental mean difference is an uncertain randomized benchmark, not known individual ground truth; we do not test differences between estimates because they share treated participants.

A logistic propensity model and a control-only linear outcome model use five stratified folds. Earnings covariates use log1p and zero flags; age has a quadratic term. Each row receives nuisance predictions from other folds. ATT uses treated residuals minus odds-weighted control residuals, divided by treated count. The influence-score CI is asymptotic and relies on nuisance regularity; the small treated sample and overlap problems can make it unreliable. Propensity clipping at 0.01/0.99 stabilizes weights but can bias the original ATT and weaken double-robustness guarantees. Four clipping thresholds are reported as a stability diagnostic, not a hidden-confounding sensitivity bound. IPW is a normalized ATT comparison; its interval is intentionally omitted rather than treating fitted weights as fixed.

## Diagnostics and limits

Control weight effective sample size is 9.2 out of 2,490; maximum absolute standardized covariate imbalance moves from 1.84 to 0.78. 74.1% of scores need clipping. Reweighting does not establish exchangeability.

A separate pre-treatment 1974-earnings placebo refits nuisance models after removing 1974 earnings and its zero indicator. The placebo estimate is $-36,725 (95% CI $-83,012 to $9,562). A nonzero placebo is evidence against the reduced adjustment design; a null placebo would not establish identification. This is a falsification diagnostic, not a substitute for unobserved-confounding analysis.

For a product launch, define eligibility and treatment timing, map a causal graph, capture pre-treatment behavior, audit common support, and run a randomized holdout where possible. No difference-in-differences claim is made: these data do not supply a defensible product rollout panel or parallel-trends design.
