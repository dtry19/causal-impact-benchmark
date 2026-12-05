# Causal identification and estimation

## Causal question

Treatment is participation in the NSW job-training intervention. Outcome is 1978 earnings. Target is ATT for the 185 treated participants in the Dehejia–Wahba subset. A graph in words is: pre-treatment demographics and earnings affect selection and later earnings; treatment may affect later earnings; unmeasured employability can affect both selection and earnings. Adjusting for measured covariates cannot block unmeasured paths automatically.

Use the 185 treated and 260 randomized controls for a benchmark. Then replace controls with 2,490 nonexperimental PSID controls; do not combine both control sources as interchangeable. The source's `data_id` is a sample label, not a participant identifier. Treated participants are reused across the two comparison designs, so the SQL output must always be grouped by sample.

## Identification assumptions

Consistency, no interference, conditional exchangeability, and sufficient control support for the treated are required for observational ATT. None is established by model accuracy or a balance test. Experimental mean difference is itself uncertain. Its interval is a large-sample Welch-style standard-error interval, not known ground truth or a formal comparison between dependent estimators.

## Implementation

Covariates: age, education, source Black/Hispanic indicators, married, no degree, 1974 earnings and 1975 earnings. The demographic indicators are historical source fields used for adjustment in a research benchmark, not recommendations for production targeting. Earnings use log1p/10 plus zero indicators. Age is centered at 30 and scaled by 10 with a quadratic; education is centered at 10 and scaled by 4. These fixed constants avoid held-out preprocessing.

Five stratified folds fit a binomial logistic propensity model and a control-only linear outcome regression. Each row gets out-of-fold predictions. With t for treatment, e for propensity, m0 for predicted untreated earnings and p for treatment share:

`ATT = mean[t*(y-m0) - (1-t)*e/(1-e)*(y-m0)] / p`

The centered influence score subtracts `t*ATT` before division by p. Its sample standard deviation divided by sqrt(n) gives an asymptotic standard error. Normal intervals require regularity and adequate nuisance estimation; the overlap failures make this fragile. Cross-fitting reduces own-observation overfitting; it does not ensure overlap or eliminate confounding. Logistic separation and outcome extrapolation remain potential failure modes.

Propensities are clipped at .01/.99 for the main analysis. Clipping at .005, .025 and .05 is also reported; it changes estimating equations and can bias the ATT. Normalized IPW is reported as a point comparison without a falsely precise fixed-weight interval. Standardized mean differences retain the original pooled group standard deviation before and after weighting, while control means use ATT odds weights. ESS = sum(w)^2/sum(w^2) describes weight concentration, not the actual number of independent participants.

## Falsification and limits

For a 1974 earnings placebo, replace the outcome with `re74`, zero out the `re74` predictor (also removing its varying zero flag), and refit both nuisance models. This reduced-covariate placebo intentionally asks whether residual selection remains detectable; its absence would not validate the full identifying assumptions. It does not estimate treatment effects on pre-treatment outcomes or directly validate the main adjustment set. Because 1975 earnings remain in this diagnostic, it is a selection diagnostic rather than a prospective time-ordered causal model for 1974.

Clipping sensitivity examines numerical/model stability only; no Rosenbaum bound or formal unmeasured-confounding robustness value is claimed. Extreme weights, high residual imbalance and extrapolation require rejecting the observational readout as a reliable launch input. Better covariates, a more comparable control population and randomized evidence are needed. Do not select the specification that happens to match the experimental estimate and present that match as independent validation.
