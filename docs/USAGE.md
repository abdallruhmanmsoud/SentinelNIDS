# SentinelNIDS Usage Guide

## Managing SentinelNIDS Services

### Start Services
```bash
./scripts/start.sh
```

### Stop Services
```bash
./scripts/stop.sh
```

### Restart Services
```bash
./scripts/restart.sh
```

### Check Service Health
```bash
./scripts/healthcheck.sh
```

## Dashboard Navigation

1. **Dashboard (`/`)**: Executive overview showing total alerts, high severity counters, protocol distribution, and attack trend charts.
2. **Live Alerts (`/alerts`)**: Real-time event log with multi-parameter search (IP, Port, Protocol, Severity).
3. **Alert Forensic Detail (`/alerts/<flow_id>`)**: Comprehensive forensic view showing packet raw payload, flow ID, and MITRE ATT&CK alignment.
4. **Rules Management (`/rules`)**: Interface to enable, disable, create, delete, and reload Suricata rules.
5. **System Health (`/system`)**: Real-time CPU, RAM, Disk, and Network performance gauges.
6. **Reports (`/reports`)**: Exporter for HTML, PDF, CSV, and JSON threat reports.

## Generating Simulated Intrusion Traffic
To inject test alerts into `eve.json` for testing:
```bash
python3 scripts/generate_sample_alerts.py --stream
```
