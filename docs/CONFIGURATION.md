# SentinelNIDS Configuration Reference

## Environment Variables (`.env`)

| Variable | Default Value | Description |
|---|---|---|
| `SECRET_KEY` | `sentinelnids_secure_random_key` | Secret key used for Flask session signing |
| `PORT` | `5000` | Port for the Flask web application |
| `ADMIN_USERNAME` | `admin` | Default admin username |
| `ADMIN_PASSWORD_HASH` | `pbkdf2:sha256:...` | Werkzeug password hash for admin user |
| `SURICATA_EVE_LOG_PATH` | `/var/log/suricata/eve.json` | Path to Suricata `eve.json` log |
| `SURICATA_RULES_PATH` | `/etc/suricata/rules/custom.rules` | Path to active custom rules file |
| `ELASTICSEARCH_ENABLED` | `false` | Enable/disable Elasticsearch backend |
| `ELASTICSEARCH_HOSTS` | `http://localhost:9200` | Elasticsearch host URI |
| `ELASTICSEARCH_INDEX` | `sentinelnids-alerts` | Elasticsearch index pattern |

## Suricata Configuration (`config/suricata.yaml.template`)
Customized for `eve-log` JSON output with payload printing enabled:
```yaml
outputs:
  - eve-log:
      enabled: yes
      filename: eve.json
      types:
        - alert:
            payload: yes
            payload-printable: yes
```
