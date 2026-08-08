#!/usr/bin/env bash
# ==============================================================================
# SentinelNIDS Restart Script
# ==============================================================================
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

./scripts/stop.sh "$@"
sleep 2
./scripts/start.sh "$@"
