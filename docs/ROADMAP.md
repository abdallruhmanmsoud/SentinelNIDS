# SentinelNIDS Project Roadmap

## Phase 1 (Current Release - v1.0.0)
- [x] Full Flask SOC Console with dark cyber Bootstrap 5 UI.
- [x] Real-time Suricata `eve.json` log parser & live alert stream.
- [x] Automated MITRE ATT&CK Enterprise framework mapping (T1046, T1110, T1071, T1059, T1190).
- [x] Complete REST API endpoints (`/api/v1/...`).
- [x] Web-based Suricata rule editor, toggle, validator, and socket reloader.
- [x] Elasticsearch template, ingest pipeline, and Kibana dashboard export.
- [x] Report exporter (HTML/PDF, CSV, JSON).

## Phase 2 (Upcoming Features)
- [ ] Multi-tenant SOC role-based access control (RBAC).
- [ ] Webhook notifications (Slack, Discord, PagerDuty, Microsoft Teams).
- [ ] AI-powered anomaly detection engine using Python scikit-learn.
- [ ] Automated PCAP packet capture download per alert flow ID.
