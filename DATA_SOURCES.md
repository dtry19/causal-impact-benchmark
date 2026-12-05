# Data provenance and terms

Publisher: [Rajeev Dehejia, NSW data download](https://users.nber.org/~rdehejia/nswdata2.html). The publisher specifies attributable non-commercial use (CC BY-NC); follow the exact [license linked on the source page](https://users.nber.org/~rdehejia/nswdata2.html). Source files are fetched from the author's NBER-hosted directory and verified using [`data/manifest.json`](data/manifest.json).

- `nsw_dw.dta`: 445 experimental observations, 185 treated and 260 controls, Dehejia–Wahba pre-intervention subset of the male NSW sample.
- `psid_controls.dta`: 2,490 nonexperimental PSID controls.
- Raw participant-level files are excluded from Git. Committed outputs contain aggregate analysis only. Dataset-derived outputs retain the publisher's attribution/noncommercial terms; the MIT license applies to code only.
- No fabricated outcomes, treatment assignments, demographic fields or product-impact claims. Synthetic arrays appear only in estimator tests.

Requested citations:

1. Dehejia, R. and Wahba, S. (1999). *Causal Effects in Non-Experimental Studies: Reevaluating the Evaluation of Training Programs*. JASA 94(448), 1053–1062.
2. Dehejia, R. and Wahba, S. (2002). *Propensity Score Matching Methods for Non-Experimental Causal Studies*. Review of Economics and Statistics 84(1), 151–161.
3. LaLonde, R. (1986). *Evaluating the Econometric Evaluations of Training Programs*. American Economic Review 76(4), 604–620.
