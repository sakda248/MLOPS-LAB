from pathlib import Path
import subprocess

subprocess.run(["dvc", "remote", "list"], check=True)
pointer = Path("data/raw/customer_churn.csv.dvc")
print("DVC pointer exists:", pointer.exists())
print("Pipeline definition exists:", Path("dvc.yaml").exists())
print("Lock file exists:", Path("dvc.lock").exists())
print("Credentials stay local:", Path(".dvc/config.local").exists())
