# Lab 3.5 — Git & GitHub Foundation

**Duration:** 45–60 minutes | **Environment:** Amazon Linux 2023 / EC2 / code-server

**Goal:** Understand code versioning and remote collaboration before Lab 4 (DagsHub). No Python dependencies, MLflow or DVC are required here. This is a separate practice repository; do not initialize Git inside the Lab 3 or Lab 4 repository for this exercise.

## Learning flow

Working directory → `git add` → Staging area → `git commit` → Local repository → `git push` → GitHub

GitHub → `git fetch` / `git pull` → Local repository / working directory

## Step 0 — Recover code-server after EC2 startup (5 min)

After completing the original S00 setup, connect to EC2 using SSH as `ec2-user`. Run on EC2, not on your laptop.

```bash
# View password privately; never share or record it
grep '^password:' ~/.config/code-server/config.yaml
sudo systemctl status pias-code-server --no-pager
sudo systemctl enable --now pias-code-server
systemctl is-active pias-code-server
sudo ss -ltnp | grep ':8080'
```

Expected: `active` and port 8080 listening. If the service is missing, complete S00 first. If startup fails:

```bash
sudo journalctl -u pias-code-server -n 50 --no-pager
```

Open code-server using the access method established in S00 (SSH tunnel if bound to localhost). Use its terminal for the rest of this lab.

## Step 1 — Create a local project (5 min)

```bash
git --version
mkdir -p ~/home/ec2-user/pias-mlops/git-github-practice
cd ~/home/ec2-user/pias-mlops/git-github-practice
git init -b main
# Replace these example values with your own identity
git config --local user.name "Student Name"
git config --local user.email "YOUR_GITHUB_EMAIL"
```

Use your GitHub verified email or GitHub-provided noreply address. Git author identity is not GitHub authentication. If Git is not installed: `sudo dnf install -y git`.

Create a tiny ML configuration project (no actual training needed):

```bash
printf '# Customer Churn Demo\n' > README.md
printf 'train:\n  algorithm: logistic\n' > params.yaml
cat > .gitignore <<'IGNORE'
.venv*/
__pycache__/
.env
*.pem
*.joblib
models/
IGNORE
git status --short
```

Expected: three untracked files (`??`). Never put credentials in these files.

## Step 2 — Stage, commit and inspect (5 min)

```bash
git add README.md params.yaml .gitignore
git status --short
git diff --cached
git commit -m "Initialize customer churn project"
git log --oneline
```

Expected: one local commit. `git add` selects content; `git commit` saves a snapshot locally. Nothing has been uploaded yet.

## Step 3 — Create GitHub repository and access token (10 min)

1. Sign into https://github.com/ in your browser.
2. Open https://github.com/new and create a **private**, empty repository named `mlops-git-basic`. Leave README, license and .gitignore unchecked to avoid unrelated histories.
3. Open Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token (https://github.com/settings/personal-access-tokens).
4. Choose your account as resource owner, select only `mlops-git-basic`, set a short expiration and Repository permissions → Contents: Read and write. Organization policy may require approval.
5. Copy the token privately. It is the HTTPS Git password, not your normal account password. Do not put it in files, URLs, screenshots or chat.

## Step 4 — Connect and push (5 min)

Replace the username with your actual GitHub login. Keep the repo name consistent.

```bash
export GH_USER="YOUR_GITHUB_USERNAME"
export GH_REPO="mlops-git-basic"
GIT_URL="https://github.com/${GH_USER}/${GH_REPO}.git"
git remote add origin "$GIT_URL"
git remote -v
# Avoid code-server askpass popups
unset GIT_ASKPASS SSH_ASKPASS
export GIT_TERMINAL_PROMPT=1
git -c core.askPass= -c credential.helper= push -u origin main
```

Enter your GitHub username and token at the prompts. Password input is invisible. Refresh GitHub and verify the three files and commit. If origin already exists, use `git remote set-url origin "$GIT_URL"` instead of `git remote add`.

### Optional — No repeated username/token prompts

For this training session only, read the token into a temporary environment variable and use a command-scoped credential helper. This bypasses prompts, not authentication. Use only with the GitHub remote verified above; never use it against an unknown host.

```bash
read -rsp 'GitHub token: ' GH_TOKEN; echo
export GH_TOKEN
# Define a session-only function scoped to github.com
ghgit() {
  GIT_TERMINAL_PROMPT=0 GIT_ASKPASS= SSH_ASKPASS= \
  git -c core.askPass= -c credential.helper= \
  -c 'credential.helper=!f() { if [ "$1" = get ]; then host=""; while IFS= read -r line && [ -n "$line" ]; do case "$line" in host=*) host=${line#host=};; esac; done; if [ "$host" = github.com ]; then printf "username=%s\npassword=%s\n" "$GH_USER" "$GH_TOKEN"; fi; fi; }; f' "$@"
}
ghgit push -u origin main
```

Use `ghgit push` or `ghgit pull --ff-only` for subsequent commands in this terminal. Never enable shell tracing (`set -x`) while handling tokens. Clear the token and function at the end. GitHub CLI or Git Credential Manager is preferred for longer-term credential management.

## Step 5 — Change, compare and push a second version (5 min)

```bash
sed -i 's/algorithm: logistic/algorithm: forest/' params.yaml
git diff
git add params.yaml
git commit -m "Change training algorithm to random forest"
git log --oneline -2
git -c core.askPass= -c credential.helper= push
```

If using the optional helper, replace the last line with `ghgit push`. Observe both commits in GitHub. This is the same parameter-versioning concept used in DVC, but no data or model artifacts are tracked here.

## Step 6 — Pull a remote change (5 min)

In GitHub, open README.md, choose Edit, add a line `Remote collaboration test`, and commit directly to main (your own practice repository only).

```bash
git -c core.askPass= -c credential.helper= fetch origin
git log --oneline HEAD..origin/main
git -c core.askPass= -c credential.helper= pull --ff-only
cat README.md
git status
```

If using the optional helper, replace the fetch/pull commands with `ghgit fetch origin` and `ghgit pull --ff-only`. Expected: new README line appears locally; working tree clean. Fetch downloads remote history; pull also integrates it.

## Additional lab A — Branch and pull request (10–15 min)

```bash
git switch -c feature/model-config
printf '  n_estimators: 50\n' >> params.yaml
git add params.yaml
git commit -m "Add random forest parameter"
git -c core.askPass= -c credential.helper= push -u origin feature/model-config
```

Open GitHub → Compare & pull request → base `main`, compare `feature/model-config` → Create pull request → Review Files changed → Merge pull request. Then:

```bash
git switch main
git -c core.askPass= -c credential.helper= pull --ff-only
cat params.yaml
```

Use `ghgit` instead for authenticated commands if configured. Discuss why review is useful before changing a production ML configuration.

## Additional lab B — Clone and verify (5–10 min)

```bash
cd ~
git -c core.askPass= -c credential.helper= clone "$GIT_URL" git-github-verify
cd git-github-verify
git log --oneline
cat params.yaml
```

Use a new destination name if it already exists. The clone demonstrates that a teammate can retrieve exactly the committed files. In Lab 4, a clone must also be followed by `dvc pull` to recover DVC-managed artifacts.

## Troubleshooting — from actual workshop issues

| Symptom | Action |
|---|---|
| Git push appears to hang | Ctrl+C; unset GIT_ASKPASS and SSH_ASKPASS; retry Step 4 or optional helper. |
| Repository not found / HTTP 404 | Verify owner, exact repo name, visibility and token permissions; use `git remote -v` then `git remote set-url origin "$GIT_URL"`. |
| Authentication failed / 403 | Use GitHub PAT rather than account password; check expiration, selected repository, Contents write permission and organization approval. |
| `remote origin already exists` | Use `git remote set-url origin "$GIT_URL"`. |
| `src refspec main does not match any` | Check `git branch --show-current` and `git log -1`; commit first, then push correct branch. |
| `fetch first` / non-fast-forward | Fetch, inspect `git log --oneline --graph --all`, integrate remote changes safely; do not force push. If you accidentally created a remote README in an otherwise empty practice repository, use a fresh empty practice repo or ask instructor to help merge unrelated histories. |
| `(END)` on screen | Press `q` or run `git --no-pager log --oneline`. |
| No changes to commit | `git status` and `git diff`; confirm you edited the intended file. |

Network test (does not expose token):

```bash
curl -I --connect-timeout 10 --max-time 20 https://github.com
```

If a token was accidentally committed, revoke it immediately on GitHub and tell the instructor; deleting the current file alone does not remove it from history.

## Cleanup and knowledge check

```bash
unset GH_TOKEN
unset -f ghgit 2>/dev/null || true
```

Keep the private practice repository for review or delete it through GitHub only if no longer needed. Revoke the short-lived token when finished.

Answer: What is the difference between add, commit and push? Why does GitHub authentication differ from Git author identity? Why should model binaries and large datasets be tracked separately from Git code?

**Next: Lab 4 — DagsHub.** Use a new separate Git repository and DagsHub token. GitHub credentials do not authenticate DagsHub. Git tracks code/config/DVC metadata; DVC tracks dataset/model files; MLflow tracks experiments and registry entries. Do not repoint this practice repository to DagsHub.

## Official references

- https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
- https://docs.github.com/en/get-started/git-basics/managing-remote-repositories
- https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git
- https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository
