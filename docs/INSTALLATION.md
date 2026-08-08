# SentinelNIDS Installation Guide

## System Prerequisites
- **Operating System**: Kali Linux 2024+, Ubuntu 22.04 LTS, or Debian 12
- **Python**: Python 3.13 or Python 3.10+
- **Privileges**: Root / sudo access (required for Suricata raw socket sniffing)

## Method 1: Automated Script Installation
Run the included installation script:
```bash
sudo ./scripts/install.sh
```

This script automatically:
1. Installs Suricata, Python dependencies, and utility tools (`jq`, `net-tools`).
2. Creates a Python virtual environment (`venv`).
3. Deploys `rules/custom.rules` to `/etc/suricata/rules/custom.rules`.
4. Initializes `logs/eve.json` with appropriate file permissions.

## Method 2: Manual Installation
1. Install system packages:
   ```bash
   sudo apt update && sudo apt install -y suricata python3 python3-pip python3-venv
   ```
2. Set up virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Copy environment configuration:
   ```bash
   cp .env.example .env
   ```

## Method 3: Docker Deployment
To launch the complete container stack (Dashboard + Elasticsearch + Kibana + Filebeat):
```bash
docker-compose up -d --build
```
