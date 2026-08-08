#!/usr/bin/env bash
# ==============================================================================
# SentinelNIDS Health Check Script
# ==============================================================================
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}[+] SentinelNIDS System Health Status:${NC}"
echo -e "--------------------------------------------------"

# Flask Dashboard Health
if curl -s http://localhost:5000/api/v1/health | grep -q "ok"; then
    echo -e "Flask Dashboard:     ${GREEN}[ONLINE - 200 OK]${NC}"
else
    echo -e "Flask Dashboard:     ${RED}[OFFLINE / UNREACHABLE]${NC}"
fi

# Suricata Process Status
if pgrep -x "suricata" > /dev/null; then
    echo -e "Suricata NIDS Engine:${GREEN}[RUNNING]${NC}"
else
    echo -e "Suricata NIDS Engine:${RED}[NOT RUNNING]${NC}"
fi

# Elasticsearch Health
if curl -s http://localhost:9200 | grep -q "number"; then
    echo -e "Elasticsearch:       ${GREEN}[ONLINE]${NC}"
else
    echo -e "Elasticsearch:       ${RED}[OFFLINE / OPTIONAL]${NC}"
fi

# Filebeat Status
if pgrep -x "filebeat" > /dev/null; then
    echo -e "Filebeat Forwarder:  ${GREEN}[RUNNING]${NC}"
else
    echo -e "Filebeat Forwarder:  ${RED}[NOT RUNNING / OPTIONAL]${NC}"
fi

echo -e "--------------------------------------------------"
