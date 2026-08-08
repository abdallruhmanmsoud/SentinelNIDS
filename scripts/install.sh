#!/usr/bin/env bash
# ==============================================================================
# SentinelNIDS Automated Installation Script for Kali Linux / Ubuntu
# ==============================================================================
set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}[+] Starting SentinelNIDS Installation...${NC}"

# Check root permissions
if [ "$EUID" -ne 0 ]; then
  echo -e "${RED}[!] Please run as root (sudo ./install.sh)${NC}"
  exit 1
fi

echo -e "${BLUE}[+] Updating package repository...${NC}"
apt-get update -y

echo -e "${BLUE}[+] Installing Suricata & Dependencies...${NC}"
apt-get install -y suricata python3 python3-pip python3-venv curl jq net-tools

echo -e "${BLUE}[+] Setting up Python Virtual Environment...${NC}"
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo -e "${BLUE}[+] Deploying Suricata Custom Rules...${NC}"
mkdir -p /etc/suricata/rules
cp rules/custom.rules /etc/suricata/rules/custom.rules

# Copy environment variables file if missing
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}[+] Created .env from .env.example${NC}"
fi

# Load SURICATA_EVE_LOG_PATH from .env or default to logs/eve.json
EVE_PATH=$(grep -E "^SURICATA_EVE_LOG_PATH=" .env | cut -d'=' -f2- | tr -d '\r' | tr -d '"' | tr -d "'")
if [ -z "$EVE_PATH" ]; then
    EVE_PATH="logs/eve.json"
fi

if [[ "$EVE_PATH" != /* ]]; then
    EVE_PATH="$PROJECT_DIR/$EVE_PATH"
fi

echo -e "${BLUE}[+] Configuring Suricata Logging at: $EVE_PATH...${NC}"
EVE_DIR="$(dirname "$EVE_PATH")"
mkdir -p "$EVE_DIR"
touch "$EVE_PATH"
chmod 666 "$EVE_PATH"

echo -e "${BLUE}[+] Configuring Suricata Socket Directory...${NC}"
mkdir -p /var/run/suricata
chmod 755 /var/run/suricata

echo -e "${GREEN}[✔] SentinelNIDS Installation Completed Successfully!${NC}"
echo -e "${GREEN}[+] Run './scripts/start.sh' to launch SentinelNIDS services.${NC}"
