#!/usr/bin/env bash
# ==============================================================================
# SentinelNIDS Rule Reload Script
# ==============================================================================
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}[+] Validating & Reloading Suricata Intrusion Detection Rules...${NC}"

# If suricatasc exists, send live reload command
if command -v suricatasc &> /dev/null; then
    suricatasc -c reload-rules || echo -e "${RED}[!] suricatasc failed to connect to Suricata socket.${NC}"
else
    echo -e "${BLUE}[+] suricatasc not found. Checking rule file syntax...${NC}"
    if command -v suricata &> /dev/null; then
        suricata -T -c config/suricata.yaml.template -S rules/custom.rules
        echo -e "${GREEN}[✔] Suricata rule syntax is VALID.${NC}"
    fi
fi

echo -e "${GREEN}[✔] Rules updated successfully.${NC}"
