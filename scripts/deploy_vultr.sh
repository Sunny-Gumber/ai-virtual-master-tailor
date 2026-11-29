#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# One-command NAVIC deployment script engineered for Vultr 0.5 vCPU (512MB–1GB RAM) VMs.
#
# Usage on your Vultr Ubuntu/Debian VM:
#   git clone https://github.com/Sunny-Gumber/ai-virtual-master-tailor.git
#   cd ai-virtual-master-tailor
#   bash scripts/deploy_vultr.sh
#
# Optional HTTPS with your domain (or free <IP>.nip.io):
#   NAVIC_DOMAIN=tailor.example.com bash scripts/deploy_vultr.sh

set -euo pipefail

echo "=== NAVIC Virtual Master Tailor — Vultr 0.5 vCPU Installer ==="

# 1. Add 2 GB swap automatically on low-RAM VMs (<= 2 GB) so Next.js build never hits OOM
TOTAL_MEM_MB=$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo 2>/dev/null || echo "2048")
TOTAL_SWAP_MB=$(awk '/SwapTotal/ {print int($2/1024)}' /proc/meminfo 2>/dev/null || echo "0")
if [ "$TOTAL_MEM_MB" -le 2048 ] && [ "$TOTAL_SWAP_MB" -lt 1500 ]; then
  echo "[1/5] Detected ${TOTAL_MEM_MB} MB RAM with ${TOTAL_SWAP_MB} MB swap — creating 2 GB swapfile..."
  if [ "$(id -u)" -eq 0 ]; then
    SUDO=""
  else
    SUDO="sudo"
  fi
  if [ ! -f /swapfile ]; then
    $SUDO fallocate -l 2G /swapfile || $SUDO dd if=/dev/zero of=/swapfile bs=1M count=2048 status=progress
    $SUDO chmod 600 /swapfile
    $SUDO mkswap /swapfile
    $SUDO swapon /swapfile
    grep -q '/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' | $SUDO tee -a /etc/fstab >/dev/null
    echo "      2 GB swapfile active."
  fi
else
  echo "[1/5] Memory check OK (${TOTAL_MEM_MB} MB RAM, ${TOTAL_SWAP_MB} MB swap)."
fi

# 2. Install Docker + Compose plugin if missing
if ! command -v docker >/dev/null 2>&1; then
  echo "[2/5] Installing Docker Engine..."
  curl -fsSL https://get.docker.com | sh
  if [ "$(id -u)" -ne 0 ]; then
    sudo usermod -aG docker "$USER" || true
  fi
else
  echo "[2/5] Docker already installed ($(docker --version))."
fi

# 3. Generate secure .env automatically if not present
PUBLIC_IP=$(curl -4 -fsS --max-time 4 https://ifconfig.me 2>/dev/null || hostname -I | awk '{print $1}')
DOMAIN="${NAVIC_DOMAIN:-}"

if [ ! -f .env ]; then
  echo "[3/5] Generating secure random secrets in .env..."
  PG_PASS=$(openssl rand -hex 20)
  JWT_KEY=$(openssl rand -hex 32)
  if [ -n "$DOMAIN" ]; then
    WEB_PORT_VAL="127.0.0.1:3000"
    CORS_VAL="https://${DOMAIN}"
  else
    WEB_PORT_VAL="80"
    CORS_VAL="http://${PUBLIC_IP},http://${PUBLIC_IP}:80"
  fi
  cat > .env <<EOF
APP_ENV=production
POSTGRES_DB=master_tailor
POSTGRES_USER=tailor
POSTGRES_PASSWORD=${PG_PASS}
JWT_SECRET_KEY=${JWT_KEY}
WEB_PORT=${WEB_PORT_VAL}
NAVIC_DOMAIN=${DOMAIN}
CORS_ORIGINS=${CORS_VAL}
EOF
  chmod 600 .env
else
  echo "[3/5] Keeping existing .env secrets."
  if [ -n "$DOMAIN" ]; then
    sed -i "s|^WEB_PORT=.*|WEB_PORT=127.0.0.1:3000|" .env
    sed -i "s|^NAVIC_DOMAIN=.*|NAVIC_DOMAIN=${DOMAIN}|" .env
    sed -i "s|^CORS_ORIGINS=.*|CORS_ORIGINS=https://${DOMAIN}|" .env
    echo "      Updated .env for automatic HTTPS on https://${DOMAIN}."
  fi
fi

# 4. Build and start containers with low-memory tuning
echo "[4/5] Building & starting NAVIC (first build takes ~3–6 mins on 0.5 vCPU)..."
DOCKER_CMD="docker"
if ! docker info >/dev/null 2>&1; then
  DOCKER_CMD="sudo docker"
fi

if [ -n "$DOMAIN" ]; then
  $DOCKER_CMD compose --profile https up -d --build
else
  $DOCKER_CMD compose up -d --build
fi

# 5. Open firewall port if UFW is active
if command -v ufw >/dev/null 2>&1 && sudo ufw status 2>/dev/null | grep -q "Status: active"; then
  echo "[5/5] Opening firewall ports in UFW..."
  sudo ufw allow 80/tcp >/dev/null || true
  if [ -n "$DOMAIN" ]; then
    sudo ufw allow 443/tcp >/dev/null || true
  fi
else
  echo "[5/5] Firewall check complete."
fi

echo ""
echo "==============================================================="
echo "  NAVIC Virtual Master Tailor is LIVE!"
if [ -n "$DOMAIN" ]; then
  echo "  Open on your mobile phone:  https://${DOMAIN}"
  echo "  (Tap Share -> Add to Home Screen / Install App!)"
else
  echo "  Open on your mobile phone:  http://${PUBLIC_IP}"
  echo "  (Tip: for automatic HTTPS + PWA install, re-run with:"
  echo "   NAVIC_DOMAIN=${PUBLIC_IP//./-}.nip.io bash scripts/deploy_vultr.sh)"
fi
echo "==============================================================="
