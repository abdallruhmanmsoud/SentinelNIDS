#!/usr/bin/env bash
# ==============================================================================
# SentinelNIDS Shutdown Script
# ==============================================================================
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo -e "${BLUE}[+] Stopping SentinelNIDS Services...${NC}"

if [ -f logs/sentinelnids.pid ]; then
    PID=$(cat logs/sentinelnids.pid)
    if kill -0 $PID 2>/dev/null; then
        kill $PID
        echo -e "${GREEN}[✔] Stopped SentinelNIDS Dashboard (PID: $PID)${NC}"
    fi
    rm -f logs/sentinelnids.pid
fi

# Stop any dangling app.py processes
pkill -f "backend/app.py" || true

if command -v docker-compose &> /dev/null && [ "$1" == "--docker" ]; then
    docker-compose down
    echo -e "${GREEN}[✔] Docker stack stopped.${NC}"
fi

echo -e "${GREEN}[✔] All SentinelNIDS processes terminated.${NC}"
