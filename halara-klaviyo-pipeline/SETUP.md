# Setup — running this pipeline in Claude Code

This repo is a Claude Code project. Once Claude Code is installed, open this folder
and it can generate every email, push templates, and create flows for you.

---

## 1. Install Claude Code (native installer — no Node.js needed)

**Windows** — Claude Code needs WSL or Git for Windows; WSL is the clean path.
1. Open **PowerShell as Administrator** and run: `wsl --install` (reboot if prompted).
2. Open the **Ubuntu** terminal (installed with WSL), then run the native installer:
   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   ```
   (Install inside WSL with the native installer to avoid Windows PATH/Node conflicts.)

**macOS / Linux**
```bash
curl -fsSL https://claude.ai/install.sh | bash
```

**Legacy npm option** (only if you prefer it; requires Node.js 18+, never use sudo):
```bash
npm install -g @anthropic-ai/claude-code
```

> Account: Claude Code needs a paid plan — Pro, Max, Team, Enterprise, or a Console (API)
> account. The free Claude.ai plan does not include Claude Code.

---

## 2. Verify + authenticate
Open a new terminal, then:
```bash
claude doctor     # checks install type, Node (if npm), auth, PATH
claude            # launches; first run opens your browser to sign in
```
If `claude` isn't found, open a fresh terminal window.

---

## 3. Open this project
In WSL/macOS/Linux, move the unzipped folder somewhere under your home dir, then:
```bash
cd ~/halara-klaviyo-pipeline
claude
```
(On Windows/WSL, keep the repo inside the Linux filesystem, e.g. `~/halara-klaviyo-pipeline`,
not `/mnt/c/...`, for speed and correct file permissions.)

---

## 4. Add your keys
```bash
cp .env.example .env
```
Edit `.env`:
```
KLAVIYO_API_KEY=pk_live_...          # Klaviyo > Settings > API keys (private key)
ANTHROPIC_API_KEY=sk-ant-...         # console.anthropic.com (for live copy generation)
HALARA_FROM_EMAIL=hello@halara.com
HALARA_FROM_LABEL=Halara
```
> No keys yet? The pipeline still runs offline: it renders from each email's `seed_copy`
> and skips the push — good for a dry run.

---

## 5. Run it (one line to Claude Code)

Inside `claude`, paste:

> **Run `make install`, then `make all`. Report the QA results and any flow that failed,
> but do not set any flow live.**

Or run the targets yourself:
```bash
make install        # deps + headless-render browser
make all            # render + QA + push 32 templates, build 9 flows (DRAFT)
```

Create a single flow in Klaviyo (Draft) and review before going live:
```bash
python -m pipeline.cli build --flow abandoned_cart --create-flow
# when you're ready — the only intentional manual step:
make golive-abandoned_cart
```

---

## What "done" looks like
- `build/*.html` — all 32 emails rendered + QA-passed
- Klaviyo account — 32 CODE templates (idempotent; re-runs update in place)
- 9 flows created in **Draft** (nothing sends until you `golive`)

Nothing emails your list until you explicitly set a flow live. That approval is the only
human step by design — everything else is hands-off.

---

## Windows shortcut: just run the PowerShell script
Don't want WSL or Make? From this folder in **PowerShell**:
```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```
It creates a venv, installs deps, loads `.env`, regenerates definitions, and builds all 9 flows
(pushes templates if your Klaviyo key is set; otherwise renders + QA only). Options:
```powershell
.\run.ps1 -Flow abandoned_cart        # one flow
.\run.ps1 -CreateFlows                # also create flows in Klaviyo (DRAFT)
.\run.ps1 -Flow abandoned_cart -CreateFlows -SetLive   # go live (intentional)
```
Or just double-click **run.bat**. (Prereq: Python 3.10+ — `winget install Python.Python.3.12`.)

---

## Drive it through Claude Code (recommended)
This repo ships with `CLAUDE.md` (project memory Claude Code auto-reads) and two slash commands,
so you barely have to type.

```bash
cd ~/halara-klaviyo-pipeline      # or your path
claude                            # launch Claude Code in the project
```
Then inside the session:
```
/build-flows                      # render + QA + push templates for all 9 flows (DRAFT-safe, no go-live)
/build-flows abandoned_cart       # just one flow
/ship-flow abandoned_cart         # create that flow in Klaviyo (DRAFT)
```
Or just talk to it — `CLAUDE.md` already tells it the commands, the offer doctrine, and the
**hard rule that it never sets a flow live unless you explicitly say so**. Example:

> Build all the flows and show me the QA results. Don't create or launch anything yet.

When you're ready to go live (your call, always):
```
Set the abandoned_cart flow live.
```
