#!/usr/bin/env bash
# 在一台全新的 Ubuntu（22.04/24.04，ARM64 或 x64）上安装 GitHub Actions 自托管运行器。
# 用法（在机器上，以有 sudo 权限的普通用户运行）：
#   ./setup.sh <owner/repo> <registration-token> [runner-name]
# token 在本地用 `gh api -X POST repos/<owner/repo>/actions/runners/registration-token --jq .token` 取得（1 小时有效）。
# 同一台机器可为多个仓库各装一个运行器：对每个仓库运行一次本脚本（目录按仓库名区分）。
set -euo pipefail
REPO=${1:?owner/repo}; TOKEN=${2:?registration token}; NAME=${3:-$(hostname)-${REPO#*/}}
ARCH=$(uname -m); case "$ARCH" in aarch64|arm64) RA=arm64;; x86_64) RA=x64;; *) echo "unsupported $ARCH"; exit 1;; esac

# 1. 流水线需要的系统工具（停车：osmium、pyosmium、tesseract、poppler；通用：git、curl、jq、unzip）
sudo apt-get update -qq
sudo apt-get install -y -qq git curl jq unzip python3 python3-pip osmium-tool poppler-utils tesseract-ocr tesseract-ocr-fra
sudo apt-get install -y -qq pyosmium || sudo apt-get install -y -qq python3-pyosmium || true
command -v gh >/dev/null || sudo apt-get install -y -qq gh || true

# 2. 运行器用户：独立用户，允许免密 sudo 只用于 apt（工作流里的 apt-get / playwright --with-deps 需要）
if ! id actions >/dev/null 2>&1; then sudo useradd -m -s /bin/bash actions; fi
echo 'actions ALL=(root) NOPASSWD: /usr/bin/apt-get, /usr/bin/apt, /usr/bin/dpkg' | sudo tee /etc/sudoers.d/actions-runner >/dev/null
sudo chmod 440 /etc/sudoers.d/actions-runner

# 3. 下载并注册运行器（最新版本）
VER=$(curl -fsSL https://api.github.com/repos/actions/runner/releases/latest | jq -r .tag_name | sed 's/^v//')
DIR=/home/actions/runner-${REPO#*/}
sudo -u actions mkdir -p "$DIR"
sudo -u actions bash -c "cd '$DIR' && curl -fsSL -o r.tgz https://github.com/actions/runner/releases/download/v$VER/actions-runner-linux-$RA-$VER.tar.gz && tar xzf r.tgz && rm r.tgz"
sudo -u actions bash -c "cd '$DIR' && ./config.sh --unattended --url 'https://github.com/$REPO' --token '$TOKEN' --name '$NAME' --labels self-hosted,linux,$( [ $RA = arm64 ] && echo ARM64 || echo X64 ) --replace"
(cd "$DIR" && sudo ./svc.sh install actions && sudo ./svc.sh start)

# 4. 定期清理磁盘（每周删 7 天前的工作区残留、apt 缓存）
echo "0 5 * * 0 root apt-get clean; find /home/actions/runner-*/_work -mindepth 2 -maxdepth 2 -mtime +7 -exec rm -rf {} + 2>/dev/null" | sudo tee /etc/cron.d/runner-cleanup >/dev/null
echo "OK: runner '$NAME' for $REPO is running. Next: set repo variable RUNNER_LABELS (see README)."
