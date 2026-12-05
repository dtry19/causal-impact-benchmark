# Causal Impact Benchmark

**Test whether observational methods can recover a randomized benchmark—and recognize when they cannot.**

A causal inference case study using the National Supported Work randomized subset and a nonexperimental PSID comparison group. It answers: **How much confidence should we place in an estimated strategy effect when the control group was not randomized?**

![Analysis results](reports/causal_diagnostics.png)

## What the analysis found

- Randomized earnings difference: **+$1,794**; replacing randomized controls with PSID controls produces a naive **−$15,205** difference.
- A five-fold cross-fitted doubly robust ATT estimate is **−$24,541**, and does **not** recover the experimental benchmark with this specification.
- Propensity weighting leaves only **9.2 effective control observations** out of 2,490 and maximum absolute standardized imbalance of **0.78**. This is a documented identification/estimation warning, not evidence of a harmful program effect.

The central deliverable is a defensible **do not rely on this observational estimate** decision, supported by overlap, balance, clipping and placebo diagnostics. The benchmark is intentionally difficult; a sophisticated estimator does not rescue weak comparison data.

## Match to the data science role

Causal inference, strategy evaluation, selection bias, propensity scores, doubly robust estimation, Python and SQL. The project follows the job listing's decision loop: define a metric, check evidence, quantify uncertainty, and recommend a next action. It demonstrates methods on public benchmark data; transfer to a social product requires its own metric and experiment design.

## Reproduce

Python 3.11 recommended; requires `curl` for verified downloads. Run from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/fetch_data.py
python src/analyze.py
```

The walkthrough notebook additionally requires a Jupyter/IPython environment; it is optional for the pipeline.

Raw inputs are downloaded locally and excluded from Git. Every input is pinned by SHA-256 in `data/manifest.json`; unexpected source changes stop the run. No API key or paid service is required. Outputs include CSV evidence, a chart, JSON diagnostics, and a decision memo. SQLite files are rebuilt locally and ignored. GitHub Actions runs tests and the full analysis, then uploads reports; it depends on public source availability. Minor floating-point/PNG differences across platforms are possible.

## Read the work

- [`reports/decision_memo.md`](reports/decision_memo.md): evidence, recommendation and limitations.
- [`docs/METHODS.md`](docs/METHODS.md): analysis choices and product interpretation.
- [`docs/WALKTHROUGH.ipynb`](docs/WALKTHROUGH.ipynb): a report-reading notebook; the authoritative pipeline is `src/analyze.py`.
- [`docs/INTERVIEW_GUIDE.md`](docs/INTERVIEW_GUIDE.md): questions to work through before discussing the project.
- [`DATA_SOURCES.md`](DATA_SOURCES.md): provenance, citations and data terms. MIT covers code only.

This is an independent, AI-assisted portfolio analysis of historical public data. It does not claim a production deployment, employer affiliation, stakeholder adoption, or measured business impact. The author should reproduce and understand the analysis before representing it in an interview.

## Companion projects

[Product Growth Forecasting](https://github.com/dtry19/product-growth-forecasting) | [A/B Testing Decision Lab](https://github.com/dtry19/ab-testing-decision-lab)
