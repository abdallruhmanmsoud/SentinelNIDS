#!/usr/bin/env bash
# ==============================================================================
# SentinelNIDS Startup Script
# ==============================================================================
set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo -e "${BLUE}[+] Launching SentinelNIDS Infrastructure...${NC}"

# Check for Docker Compose setup option
if command -v docker-compose &> /dev/null && [ "$1" == "--docker" ]; then
    echo -e "${BLUE}[+] Starting via Docker Compose...${NC}"
    docker-compose up -d
    echo -e "${GREEN}[✔] Docker stack started.${NC}"
    exit 0
fi

# Local Standalone Startup
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# 1. Verify required directories
mkdir -p logs
mkdir -p rules
mkdir -p /var/run/suricata 2>/dev/null || mkdir -p "$PROJECT_DIR/logs"

# 2. Verify/create single source of truth log file path
if [ -f ".env" ]; then
    EVE_PATH=$(grep -E "^SURICATA_EVE_LOG_PATH=" .env | cut -d'=' -f2- | tr -d '\r' | tr -d '"' | tr -d "'")
fi
if [ -z "$EVE_PATH" ]; then
    EVE_PATH="logs/eve.json"
fi

if [[ "$EVE_PATH" != /* ]]; then
    EVE_PATH="$PROJECT_DIR/$EVE_PATH"
fi

EVE_DIR="$(dirname "$EVE_PATH")"
if [ ! -d "$EVE_DIR" ]; then
    echo -e "${BLUE}[+] Creating log directory: $EVE_DIR${NC}"
    mkdir -p "$EVE_DIR"
fi

if [ ! -f "$EVE_PATH" ]; then
    echo -e "${BLUE}[+] Initializing log file: $EVE_PATH${NC}"
    touch "$EVE_PATH"
fi
echo -e "${GREEN}[✔] Verified EVE log path: $EVE_PATH${NC}"

# 3. Clean up stale PID and socket files safely if process is no longer running
SOCKET_PATH="/var/run/suricata/suricata-command.socket"
if ! pgrep -x "suricata" > /dev/null; then
    rm -f /run/suricata.pid /var/run/suricata.pid 2>/dev/null || true
    rm -f "$SOCKET_PATH" 2>/dev/null || true
fi

# 4. Check & Start Suricata Engine
if pgrep -x "suricata" > /dev/null; then
    echo -e "${GREEN}[✔] Suricata engine is running.${NC}"
else
    if command -v suricata &> /dev/null; then
        echo -e "${BLUE}[+] Starting Suricata background engine...${NC}"
        suricata -c config/suricata.yaml.template -i eth0 -D || true
        
        # Wait up to 5 seconds for socket creation and process start
        counter=0
        while [ $counter -lt 5 ]; do
            if pgrep -x "suricata" > /dev/null && [ -S "$SOCKET_PATH" ]; then
                break
            fi
            sleep 1
            ((counter++))
        done

        if pgrep -x "suricata" > /dev/null; then
            echo -e "${GREEN}[✔] Suricata engine started successfully.${NC}"
        else
            echo -e "${RED}[!] WARNING: Suricata engine failed to start or requires root/sudo privileges.${NC}"
        fi
    else
        echo -e "${BLUE}[!] Suricata binary not found in PATH. Skipping raw packet capture engine.${NC}"
    fi
fi

# 5. Verify Unix Command Socket if Suricata process is running
if pgrep -x "suricata" > /dev/null; then
    if [ ! -S "$SOCKET_PATH" ]; then
        echo -e "${RED}[!] ERROR: Suricata is running but Unix command socket not found at $SOCKET_PATH${NC}"
        echo -e "${RED}[!] Ensure 'unix-command' is enabled in suricata.yaml template.${NC}"
        exit 1
    fi
    echo -e "${GREEN}[✔] Suricata command socket verified: $SOCKET_PATH${NC}"
fi

# 6. Start Flask Management Dashboard
echo -e "${BLUE}[+] Starting SentinelNIDS Flask Management Dashboard on http://localhost:5000${NC}"
export FLASK_APP=backend/app.py
export FLASK_ENV=production

python3 backend/app.py > logs/sentinelnids.log 2>&1 &
PID=$!
echo $PID > logs/sentinelnids.pid

# 7. Verify Flask is reachable
echo -e "${BLUE}[+] Verifying Flask dashboard reachability...${NC}"
counter=0
FLASK_OK=false
while [ $counter -lt 10 ]; do
    if curl -s http://127.0.0.1:5000/api/v1/health | grep -q "ok"; then
        FLASK_OK=true
        break
    fi
    sleep 1
    ((counter++))
done

if [ "$FLASK_OK" = true ]; then
    echo -e "${GREEN}[✔] SentinelNIDS Dashboard started successfully! (PID: $PID)${NC}"
    echo -e "${GREEN}[+] Access Web UI at http://localhost:5000${NC}"
else
    echo -e "${RED}[!] ERROR: Flask Dashboard failed to respond on http://localhost:5000. Check logs/sentinelnids.log${NC}"
    exit 1
fi
