# DagsHub B03 — Standalone Customer Churn MLOps Lab

A **new classification problem** and a **new DVC/Git project** that integrates both MLflow and DVC with DagsHub.

- Inputs: tenure months, monthly spend, support tickets, days since login
- Target: `outcome` (`1` = churn; `0` = stay)
- Data: 360 **synthetic** examples with a fixed seed (not real customer records)
- Workflow: `src/preprocess.py → src/train.py → src/evaluate.py → src/predict.py`
- DVC: `dvc.yaml`, `params.yaml`, tracked data, model, and metrics
- MLflow: experiment/run, parameters, train/test dataset inputs, model artifact, metrics, optional registry
- DagsHub: Git remote, DVC S3-compatible remote, MLflow tracking server

**Follow `LAB.md` from Step 0.** Run commands from this folder (not from the workshop root). The guided edition stores source files in `solutions/src/` until students copy the Markdown code into `src/`.

This standalone project intentionally does **not** depend on `2_mlflow_lab/data/raw/data.csv` or the earlier student-pass/fail labs. Advanced Labs A01–A07 remain separate exercises.


## Feature-Focused DagsHub Practice (v19)

After the complete Customer Churn B03 lab, see [G01–G06 Feature Labs](FEATURE_LABS.md) for remote connectivity, shared DVC storage, shared experiment submission, fair comparison, registry champion, and cross-machine reproducibility.
