#!/usr/bin/env bash
# ==============================================================================
# SentinelNIDS Production Startup Script
# ==============================================================================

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

# Local Standalone Startup & Virtual Environment
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# 1. Verify required directories
mkdir -p logs
mkdir -p rules
mkdir -p /var/run/suricata 2>/dev/null || true

# 2. Verify/create single source of truth log file path
EVE_PATH=""
if [ -f ".env" ]; then
    EVE_PATH=$(grep -E "^SURICATA_EVE_LOG_PATH=" .env | head -n 1 | cut -d'=' -f2- | tr -d '\r' | tr -d '"' | tr -d "'")
fi
if [ -z "$EVE_PATH" ]; then
    EVE_PATH="logs/eve.json"
fi

if [[ "$EVE_PATH" != /* ]]; then
    EVE_PATH="$PROJECT_DIR/$EVE_PATH"
fi

EVE_DIR="$(dirname "$EVE_PATH")"
if [ ! -d "$EVE_DIR" ]; then
    mkdir -p "$EVE_DIR"
fi

if [ ! -f "$EVE_PATH" ]; then
    touch "$EVE_PATH"
fi
echo -e "${BLUE}[+] Verifying EVE log path: $EVE_PATH${NC}"

# 3. Clean up stale Flask processes if previously running
if [ -f "logs/sentinelnids.pid" ]; then
    OLD_PID=$(cat logs/sentinelnids.pid)
    if [ -n "$OLD_PID" ] && kill -0 "$OLD_PID" 2>/dev/null; then
        kill "$OLD_PID" 2>/dev/null || true
        sleep 1
    fi
    rm -f logs/sentinelnids.pid
fi

# 4. Check & Start Suricata Engine
SOCKET_PATH="/var/run/suricata/suricata-command.socket"

if pgrep -x "suricata" > /dev/null 2>&1; then
    echo -e "${GREEN}[+] Suricata engine is already running.${NC}"
else
    if command -v suricata > /dev/null 2>&1; then
        echo -e "${BLUE}[+] Starting Suricata background engine...${NC}"
        # Clean stale socket/pid if suricata is not running
        rm -f /run/suricata.pid /var/run/suricata.pid 2>/dev/null || true
        rm -f "$SOCKET_PATH" 2>/dev/null || true

        # Start Suricata in background daemon mode
        suricata -c config/suricata.yaml.template -i eth0 -D > /dev/null 2>&1 || true

        # Wait up to 3s for daemon startup
        counter=0
        while [ $counter -lt 3 ]; do
            if pgrep -x "suricata" > /dev/null 2>&1; then
                break
            fi
            sleep 1
            counter=$((counter + 1))
        done

        if pgrep -x "suricata" > /dev/null 2>&1; then
            echo -e "${GREEN}[+] Suricata started successfully.${NC}"
        else
            echo -e "${BLUE}[!] Suricata standalone engine skipped (requires root/sudo or eth0 interface).${NC}"
        fi
    else
        echo -e "${BLUE}[!] Suricata binary not found in PATH. Skipping raw packet capture engine.${NC}"
    fi
fi

# 5. Verify Unix Command Socket if Suricata process is running
if pgrep -x "suricata" > /dev/null 2>&1; then
    if [ -S "$SOCKET_PATH" ]; then
        echo -e "${GREEN}[+] Suricata command socket verified: $SOCKET_PATH${NC}"
    fi
fi

# 6. Start Flask Management Dashboard
echo -e "${BLUE}[+] Starting SentinelNIDS Flask Management Dashboard...${NC}"
export FLASK_APP=backend/app.py
export FLASK_ENV=production

python3 backend/app.py > logs/sentinelnids.log 2>&1 &
PID=$!
echo $PID > logs/sentinelnids.pid

# 7. Verify Flask is listening on port 5000 / reachable
echo -e "${BLUE}[+] Verifying Flask dashboard reachability...${NC}"
counter=0
FLASK_OK=false

while [ $counter -lt 10 ]; do
    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:5000/api/v1/health 2>/dev/null || echo "000")
    if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "302" ]; then
        FLASK_OK=true
        break
    fi
    sleep 1
    counter=$((counter + 1))
done

if [ "$FLASK_OK" = true ]; then
    echo -e "${GREEN}[+] SentinelNIDS Dashboard started! (PID: $PID)${NC}"
    echo -e "${GREEN}[+] Access Web UI at http://localhost:5000${NC}"
else
    echo -e "${RED}[!] ERROR: Flask Dashboard failed to respond on http://localhost:5000 (HTTP $HTTP_CODE).${NC}"
    echo -e "${RED}[!] Last log entries from logs/sentinelnids.log:${NC}"
    if [ -f "logs/sentinelnids.log" ]; then
        tail -n 20 logs/sentinelnids.log
    fi
    exit 1
fi
