# SentinelNIDS Troubleshooting Guide

## Common Issues & Resolutions

### 1. Suricata Engine Fails to Start
- **Symptom**: `suricata: permission denied` or `cannot open interface eth0`.
- **Solution**: Ensure Suricata is executed as root: `sudo suricata -c config/suricata.yaml.template -i eth0`.

### 2. No Alerts Displaying on Dashboard
- **Symptom**: Live Alerts table displays "No matching alerts found".
- **Solution**:
  1. Check if `logs/eve.json` exists and is readable: `ls -l logs/eve.json`.
  2. Run the sample alert generator script: `python3 scripts/generate_sample_alerts.py`.

### 3. Rule Reload Socket Connection Failed
- **Symptom**: `suricatasc reload-rules` fails with socket error.
- **Solution**: Verify `SURICATA_SOCKET_PATH` in `.env` matches `/var/run/suricata/suricata-command.socket`.

### 4. Elasticsearch Connection Error
- **Symptom**: `Elasticsearch ping failed`.
- **Solution**: Set `ELASTICSEARCH_ENABLED=false` in `.env` to run in standalone JSON log parsing mode.
