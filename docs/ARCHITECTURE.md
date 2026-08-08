# SentinelNIDS System Architecture

## Overview
SentinelNIDS combines network packet inspection, centralized log management, and interactive SOC administration into a single modular ecosystem.

### Core Components
1. **Suricata Engine**: Operates in AF_PACKET mode on network interfaces (e.g. `eth0`), executing signature matching rules in `rules/custom.rules` and writing structured JSON event records to `/var/log/suricata/eve.json`.
2. **Alert Engine & Parser (`AlertService`)**: Reads and parses `eve.json` events in real time. Features fallback logic so the Flask UI works seamlessly in standalone deployments or fully indexes into Elasticsearch.
3. **MITRE ATT&CK Mapping Engine (`MitreService`)**: Translates Suricata `classtype` metadata and rule `sid` fields into MITRE ATT&CK tactics, technique IDs (T1046, T1110, T1071, T1059, T1190), descriptions, and remediation guidance.
4. **Rule Management Engine (`RuleService`)**: Handles CRUD operations on Suricata rule files, enforces syntax checking via `validators.py`, and triggers live engine reloads via `suricatasc` command sockets.
5. **System Telemetry (`SystemService`)**: Monitors host CPU, RAM, disk, and network interfaces using `psutil`, providing real-time status gauges.
6. **Report Generator (`ReportService`)**: Compiles security telemetry into printable HTML/PDF executive summaries, CSV audit logs, and JSON data dumps.
7. **Frontend Console**: Glassmorphism UI built with Bootstrap 5, FontAwesome icons, Chart.js, and Vanilla JS AJAX polling.
