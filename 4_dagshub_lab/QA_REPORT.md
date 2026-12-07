# B03 — Verification report (v17)

**Project:** standalone Customer Churn Classification with Git + DVC + remote MLflow on DagsHub.

- Input dataset: 360 fully synthetic records, 4 features, `outcome` label; no real personal data.
- New three-stage pipeline: `preprocess → train → evaluate`, plus local/registry prediction and run comparison.
- Local smoke test: 270 training rows, 90 held-out test rows; 65.56% test accuracy and 0.4918 F1 on this seeded synthetic dataset.
- Python scripts: syntax compiled; preprocessing, RandomForest training, evaluation, and local inference executed successfully with a **simulated MLflow interface** (no server access).
- `dvc.yaml` / `params.yaml`: YAML parsed, dependencies and stages checked by static inspection.
- Documentation: source code in `LAB.md` reproduces the supplied Python files exactly in order.
- Secrets: original uploaded Git history, DVC caches and hardcoded access credentials were not included. Token is requested at runtime and stored for DVC only under the Git-ignored `.dvc/config.local`.
- **Not tested live:** installing DVC/MLflow on EC2, authenticating with DagsHub, `dvc repro` through the DVC CLI, `dvc push`, remote MLflow model registration, and Git push. These require packages, a remote repository, and a user-owned token.
- The previous Student Pass/Fail basic and advanced modules remain separate and unchanged in teaching scope.

The new customer-churn accuracy is a **local smoke test**, not a promise of production performance.
