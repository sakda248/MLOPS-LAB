# S00 — EC2 + code-server setup

**Goal:** Create a browser-based IDE on Amazon Linux 2023 and a Python 3.11 environment for this workshop.

## Before you start

Use Amazon Linux 2023 with an EC2 `t3.xlarge` (4 vCPU / 16 GiB RAM) and an 80 GiB gp3 EBS volume. Allow inbound SSH TCP/22 and TCP/8080 from your public IP `/32` only. Run as `ec2-user`, not root. The installer enables plain HTTP for temporary lab use only. HTTP does not encrypt passwords or traffic.

## One-copy setup commands (run once after creating both files)

In **Guided**, create `setup_code_server.sh` and `check_environment.py` from the source blocks below **before** executing this. In **Ready**, they already exist.

```bash
# STEP 1 — Install and start code-server on the EC2 instance
cd ~/pias-mlops
bash 1_setup/code/setup_code_server.sh

# STEP 2 — Create and activate Python 3.11
[ -d .venv11 ] || python3.11 -m venv .venv11
source .venv11/bin/activate
python -m pip install --upgrade pip

# STEP 3 — Install workshop prerequisites and verify
python -m pip install -r 1_setup/requirements.txt
python 1_setup/code/check_environment.py
```

Run this block **once after building the scripts**, not every time you open a terminal. Later sessions only need `source .venv11/bin/activate`.

### Step 1 — Create `1_setup/code/setup_code_server.sh`

In **Guided**, create this file and append the blocks in order. The combined blocks equal the instructor solution. In **Ready**, inspect and run the existing file.

**File header**

```bash
#!/usr/bin/env bash
```

**STEP 1 — Install prerequisites**

```bash
# STEP 1 - Install code-server prerequisites on Amazon Linux 2023.
set -euo pipefail
[[ $(id -un) == ec2-user ]] || { echo "Run as ec2-user, not root"; exit 1; }
sudo dnf install -y git openssl tar gzip ca-certificates python3.11 python3.11-pip
curl --version  # Amazon Linux 2023 includes curl-minimal; do not install conflicting curl.
curl -fsSL https://code-server.dev/install.sh -o /tmp/install-code-server.sh
sh /tmp/install-code-server.sh --method=standalone
"$HOME/.local/bin/code-server" --version
```

**STEP 2 — Configure HTTP**

```bash
# STEP 2 - Listen on all interfaces with password authentication.
# Plain HTTP; restrict inbound TCP 8080 to your IP.
mkdir -p "$HOME/.config/code-server"
PASSWORD=$(openssl rand -hex 16)
cat > "$HOME/.config/code-server/config.yaml" <<EOF
bind-addr: 0.0.0.0:8080
auth: password
password: $PASSWORD
cert: false
EOF
chmod 600 "$HOME/.config/code-server/config.yaml"
```

**STEP 3 — Create and verify systemd service**

```bash
# STEP 3 - Start code-server automatically after reboot.
mkdir -p "$HOME/pias-mlops"
sudo tee /etc/systemd/system/pias-code-server.service >/dev/null <<EOF
[Unit]
Description=PIAS code-server
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$USER
Environment=HOME=$HOME
WorkingDirectory=$HOME/pias-mlops
ExecStart=$HOME/.local/bin/code-server --config $HOME/.config/code-server/config.yaml $HOME/pias-mlops
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload
sudo systemctl enable pias-code-server
sudo systemctl restart pias-code-server
curl -I --retry 10 --retry-connrefused --retry-delay 2 --connect-timeout 5 http://127.0.0.1:8080
sudo systemctl status --no-pager pias-code-server
printf 'code-server password: %s\n' "$PASSWORD"
```

### Step 2 — Run the code-server installer (EC2 terminal)

Run the **one-copy setup block** above after completing the two Guided source files. To check the listener afterward: `sudo ss -ltnp | grep :8080`.

### Step 3 — Access code-server from your browser

Allow inbound TCP/8080 and SSH TCP/22 from your public IP `/32` in the EC2 Security Group. Remove unused TCP/443 rules.

Open `http://YOUR_EC2_PUBLIC_IP:8080` using the current public IP. The installer prints the login password; rerunning it generates a new password.

**Security warning:** Plain HTTP sends passwords and traffic without encryption. Use only for an isolated temporary workshop; for safer access use `ssh -L 8080:127.0.0.1:8080 ec2-user@YOUR_EC2_PUBLIC_IP` and open `http://localhost:8080`.

Check locally on EC2: `curl -I http://127.0.0.1:8080`.

### Step 4 — Create the Python 3.11 virtual environment (workshop root, EC2 terminal)

This is included in the **one-copy setup block** above. Afterward, check `python --version` (Python 3.11) and `python -m pip check`.

Correct syntax is **`venv`**, not `vnev`. Use `source .venv11/bin/activate`, not `source /venv11/bin/activate` (which points to a different absolute path).

### Step 5 — Create `1_setup/code/check_environment.py`

Copy these blocks in order in the Guided edition; in Ready, the script is already supplied.

**STEP 1 — Check Python**

```python
# STEP 1 - Check the interpreter version.
import sys
print("Python version:", sys.version.split()[0])
```

**STEP 2 — Check installed ML packages**

```python
# STEP 2 - Check packages needed for the ML training labs.
import pandas
import sklearn
print("pandas:", pandas.__version__)
print("scikit-learn:", sklearn.__version__)
```

## Learning questions

- How is `0.0.0.0:8080` (a server listen address) different from allowing `0.0.0.0/0` (anyone on the Internet) in an EC2 Security Group?
- Why must we activate the same Python virtual environment before every lab?
- What is the difference between a systemd service and a Python script?

## Troubleshooting

- **`curl` conflict**: do not install the full `curl` package when Amazon Linux already provides `curl-minimal`.
- **No `python3.11`**: run the `dnf` install step and check `python3.11 --version`.
- **Blank Markdown Preview**: use a publicly trusted TLS certificate if the browser blocks Webviews or service workers.
- **Cannot access code-server**: check `sudo systemctl status pias-code-server`, `sudo ss -ltnp | grep ':8080'`, the current EC2 public IP, and your inbound TCP/8080 rule restricted to your own IP.
