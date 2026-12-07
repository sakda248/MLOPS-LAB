#!/usr/bin/env bash

# STEP 1 - Install code-server prerequisites on Amazon Linux 2023.
set -euo pipefail
[[ $(id -un) == ec2-user ]] || { echo "Run as ec2-user, not root"; exit 1; }
sudo dnf install -y git openssl tar gzip ca-certificates python3.11 python3.11-pip
curl --version  # Amazon Linux 2023 includes curl-minimal; do not install conflicting curl.
curl -fsSL https://code-server.dev/install.sh -o /tmp/install-code-server.sh
sh /tmp/install-code-server.sh --method=standalone
"$HOME/.local/bin/code-server" --version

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
