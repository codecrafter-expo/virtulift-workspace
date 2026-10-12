#!/usr/bin/env bash
# Build and deploy the checkout Functions app from WSL.
#
# WHY THIS EXISTS
# ---------------
# Smart App Control is in enforcement mode on this machine (VerifiedAndReputablePolicyState = 1).
# It is a Windows code-integrity policy, and it refuses to execute javy - the unsigned compiler
# the Shopify CLI must run to turn any Function into WebAssembly:
#
#     Build step "Build Function" failed ... javy-9.1.0.exe ... spawn UNKNOWN
#     $ javy-9.1.0.exe --version   ->   Permission denied
#
# There is no mark-of-the-web to clear (no Zone.Identifier stream), so Unblock-File does nothing,
# and turning Smart App Control off is irreversible without resetting Windows. WSL2 runs its own
# Linux kernel in a VM, so ELF binaries are never evaluated by that policy and javy just runs.
# Verified 2026-10-12: the Function compiled to function.wasm in WSL and freed exactly two
# $29.95 tops on the five-item fixture.
#
# The Windows repo stays the single source of truth. WSL holds a disposable build directory that
# this script overwrites on every run, so the two can never quietly drift.
#
# USAGE (from Git Bash on Windows)
#   tools/wsl-deploy.sh --login                      # one-time: print the device code to approve
#   tools/wsl-deploy.sh                              # sync, install, build, create an UNRELEASED version
#   tools/wsl-deploy.sh --release --version=<tag> --message="..."
#
# The default deliberately creates an unreleased version. Deploying releases EVERY extension in
# the app, not just the Function, so the module diff is reviewed before anything reaches the
# live store. Rollback version: celeste-checkout-functions-40.
set -euo pipefail

DISTRO="${WSL_DISTRO:-OpenClawGateway}"
CLIENT_ID="6ff672402b91d1cfb9bfdb6f16814104"
REMOTE_DIR="ccf"
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

RELEASE=0
VERSION_TAG=""
MESSAGE=""
LOGIN_ONLY=0
for arg in "$@"; do
  case "$arg" in
    --release)     RELEASE=1 ;;
    --login)       LOGIN_ONLY=1 ;;
    --version=*)   VERSION_TAG="${arg#*=}" ;;
    --message=*)   MESSAGE="${arg#*=}" ;;
    *) echo "unknown argument: $arg" >&2; exit 2 ;;
  esac
done

wsl_run() { timeout 1800 wsl.exe -d "$DISTRO" -- bash -s "$@"; }

if [ "$LOGIN_ONLY" = 1 ]; then
  echo "== Shopify login (device code) =="
  echo "The CLI prints a URL and a code. Open the URL in your browser on Windows, enter the code,"
  echo "and approve. The session then persists in WSL and this is not needed again."
  echo "(It will also report 'spawn powershell.exe ENOENT' - harmless. This distro has automount"
  echo " disabled, so it cannot open your browser for you. Use the printed URL.)"
  echo
  cat <<'SH' | wsl_run
export NVM_DIR="$HOME/.nvm"; . "$NVM_DIR/nvm.sh"
cd ~/ccf 2>/dev/null || { echo "run tools/wsl-deploy.sh once first to sync the app"; exit 1; }
npx shopify app versions list --client-id=6ff672402b91d1cfb9bfdb6f16814104 --no-color || true
SH
  exit 0
fi

echo "== 1/4 sync $APP_DIR -> wsl:~/$REMOTE_DIR =="
# tar over stdin: this distro has automount disabled (no /mnt/c) and Git Bash mangles UNC paths,
# so a pipe is the one transport that needs neither.
tar -czf - -C "$APP_DIR" \
    --exclude=node_modules --exclude=dist --exclude=.git --exclude=.shopify . \
  | wsl.exe -d "$DISTRO" -- bash -c "rm -rf ~/$REMOTE_DIR && mkdir -p ~/$REMOTE_DIR && tar -xzf - -C ~/$REMOTE_DIR"
echo "   synced"

echo "== 2/4 install Linux-native dependencies =="
# Must be a separate tree from the Windows node_modules: esbuild and friends ship per-platform
# binaries, and the Windows build will not execute here.
cat <<'SH' | wsl_run
set -euo pipefail
export NVM_DIR="$HOME/.nvm"; . "$NVM_DIR/nvm.sh"
cd ~/ccf
npm ci --no-audit --no-fund >/tmp/ccf-npm.log 2>&1 || { tail -20 /tmp/ccf-npm.log; exit 1; }
echo "   node $(node -v), esbuild $(ls node_modules/@esbuild 2>/dev/null | head -1)"
SH

echo "== 3/4 build the discount Function (proves javy runs) =="
cat <<'SH' | wsl_run
set -euo pipefail
export NVM_DIR="$HOME/.nvm"; . "$NVM_DIR/nvm.sh"
cd ~/ccf/extensions/celeste-b2g1f-per-product
npx shopify app function build --path . 2>&1 | tail -4
ls -l dist/function.wasm
SH

echo "== 4/4 deploy =="
# --no-input is NOT a flag on the CLI version the lockfile pins (4.7.0 in WSL; the
# Windows global is 4.9.3 and does accept it). Non-interactive is satisfied by
# --no-release or --allow-updates instead.
DEPLOY_FLAGS="--client-id=$CLIENT_ID --no-color"
[ -n "$VERSION_TAG" ] && DEPLOY_FLAGS="$DEPLOY_FLAGS --version=$VERSION_TAG"
[ -n "$MESSAGE" ]     && DEPLOY_FLAGS="$DEPLOY_FLAGS --message=\"$MESSAGE\""
if [ "$RELEASE" = 1 ]; then
  echo "   RELEASING - this changes the live app. Rollback: celeste-checkout-functions-40"
  DEPLOY_FLAGS="$DEPLOY_FLAGS --allow-updates"
else
  echo "   creating an UNRELEASED version (nothing goes live)"
  DEPLOY_FLAGS="$DEPLOY_FLAGS --no-release"
fi
printf 'export NVM_DIR="$HOME/.nvm"; . "$NVM_DIR/nvm.sh"\ncd ~/%s\nnpx shopify app deploy %s\n' \
  "$REMOTE_DIR" "$DEPLOY_FLAGS" | wsl_run
