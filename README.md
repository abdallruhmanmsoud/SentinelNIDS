# 🛡️ SentinelNIDS: Enterprise Network Intrusion Detection System & SOC Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python Version](https://img.shields.io/badge/Python-3.13%2B-brightgreen.svg)](https://python.org)
[![Flask Framework](https://img.shields.io/badge/Framework-Flask--3.0-black.svg)](https://flask.palletsprojects.com/)
[![Suricata NIDS](https://img.shields.io/badge/IDS-Suricata--7.0-red.svg)](https://suricata.io)
[![Elasticsearch](https://img.shields.io/badge/Stack-Elasticsearch--8.14-orange.svg)](https://elastic.co)
[![MITRE ATT&CK](https://img.shields.io/badge/Framework-MITRE%20ATT%26CK--Enterprise-yellow.svg)](https://attack.mitre.org/)

**SentinelNIDS** is a production-grade, modular, open-source Network Intrusion Detection System (NIDS) and Security Operations Center (SOC) management platform. It integrates **Suricata** deep packet inspection, **Filebeat**, **Elasticsearch**, **Kibana**, and a custom **Python/Flask** web console for real-time alert analysis, automated MITRE ATT&CK mapping, rule management, host metrics, and executive threat reporting.

---

## 🌟 Key Features

- ⚡ **Real-Time Intrusion Monitoring**: Continuous streaming and automated polling of Suricata `eve.json` alerts without requiring full-page reloads.
- 🎯 **MITRE ATT&CK Framework Mapping**: Automatic alignment of Suricata alert categories and signature SIDs to MITRE ATT&CK Enterprise tactics, technique IDs (T1046, T1110, T1071, T1059, T1190), and mitigation guidance.
- ⚙️ **Interactive Rule Management**: Web-based UI to create, toggle (enable/disable), delete, validate syntax, and trigger live `suricatasc` socket reloads.
- 📊 **Elasticsearch & Kibana Integration**: Native index templates, ingest pipelines, and importable saved objects (`sentinel_dashboards.ndjson`).
- 📈 **SOC Threat Analytics**: Detailed breakdown of top attacker IPs, victim targets, protocol distributions, and severity trends via Chart.js.
- 💻 **Host Infrastructure Monitoring**: Real-time CPU, RAM, Disk, and Network adapter metrics collected via `psutil`.
- 📑 **Compliance Threat Reporting**: Exportable threat intelligence reports in printable HTML/PDF, CSV audit logs, and structured JSON formats.
- 🔒 **Enterprise Security**: Password hashing (PBKDF2 SHA-256), session management, input validation, and role-based route protection.

---

## 🏗️ System Architecture

```
[ Network Traffic ]
       │
       ▼
[ Suricata NIDS Engine ] ───> [ logs/eve.json ]
                                     │
            ┌────────────────────────┴────────────────────────┐
            ▼                                                 ▼
   [ Filebeat Log Forwarder ]                        [ Flask Backend API ]
            │                                                 │
            ▼                                                 ├─► Alert Parser & Search
  [ Elasticsearch Cluster ]                                  ├─► MITRE ATT&CK Mapper
            │                                                 ├─► Rule Engine & Validator
            ▼                                                 ├─► Host Health (psutil)
   [ Kibana Dashboards ]                                     └─► Threat Report Generator
                                                                      │
                                                                      ▼
                                                           [ Bootstrap 5 Glassmorphism UI ]
```

---

## 📁 Repository Structure

```text
SentinelNIDS/
├── README.md                  # Project overview & documentation
├── LICENSE                    # MIT Open Source License
├── requirements.txt           # Python dependencies
├── docker-compose.yml         # Containerized cluster stack definition
├── Dockerfile                 # Dashboard container image definition
├── .env.example               # Environment variables template
├── docs/                      # Technical documentation suite
│   ├── ARCHITECTURE.md
│   ├── INSTALLATION.md
│   ├── USAGE.md
│   ├── CONFIGURATION.md
│   ├── TROUBLESHOOTING.md
│   ├── API.md
│   ├── CONTRIBUTING.md
│   └── ROADMAP.md
├── config/                    # Configuration templates (Suricata & Filebeat)
├── rules/                     # Custom Suricata rules & MITRE ATT&CK mapping JSON
├── scripts/                   # Automated shell management & sample alert generator
├── backend/                   # Flask modular application (Blueprints, Services, Models)
├── frontend/                  # Templates (Bootstrap 5) & Static assets (CSS, JavaScript)
├── elasticsearch/             # Index templates & ingest pipelines
├── kibana/                    # Importable saved Kibana dashboard NDJSON
├── tests/                     # Comprehensive Pytest test suite
└── sample_data/               # Sample eve.json & alert fixtures
```

---

## 🚀 Quick Start (Kali Linux / Ubuntu)

### Option 1: Native Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-org/SentinelNIDS.git
   cd SentinelNIDS
   ```

2. **Run the Automated Installer**:
   ```bash
   sudo ./scripts/install.sh
   ```

3. **Generate Sample Intrusion Alerts**:
   ```bash
   python3 scripts/generate_sample_alerts.py --stream
   ```

4. **Launch SentinelNIDS Dashboard**:
   ```bash
   ./scripts/start.sh
   ```
   Open your browser at `http://localhost:5000` (Default Login: `admin` / `admin123`).

---

### Option 2: Docker Compose Setup

Launch the entire stack (Elasticsearch, Kibana, Filebeat, and SentinelNIDS Dashboard) with Docker Compose:

```bash
docker-compose up -d
```

- **Flask Dashboard**: `http://localhost:5000`
- **Kibana Console**: `http://localhost:5601`
- **Elasticsearch API**: `http://localhost:9200`

---

## 🧪 Running Unit & Integration Tests

Execute the Pytest suite to verify rule syntax parsers, authentication, alert services, and REST API endpoints:

```bash
pytest tests/ -v
```

---

## 📜 License

Distributed under the [MIT License](LICENSE). See `LICENSE` for details.
