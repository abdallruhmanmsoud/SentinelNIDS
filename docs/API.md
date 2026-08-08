# SentinelNIDS REST API Reference

Base URL: `/api/v1`

## Endpoints Summary

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/health` | Returns system health metrics and component statuses |
| `GET` | `/api/v1/alerts` | Query alerts (params: `ip`, `port`, `proto`, `severity`, `limit`) |
| `GET` | `/api/v1/alerts/<flow_id>` | Get alert detail by flow ID |
| `GET` | `/api/v1/analytics` | Get aggregated threat intelligence statistics |
| `GET` | `/api/v1/rules` | List all Suricata rules from `custom.rules` |
| `POST` | `/api/v1/rules` | Create a new Suricata rule |
| `POST` | `/api/v1/rules/<sid>/toggle` | Enable or disable rule by SID |
| `DELETE` | `/api/v1/rules/<sid>` | Delete rule by SID |
| `POST` | `/api/v1/rules/reload` | Trigger live Suricata rule reload |
| `POST` | `/api/v1/rules/validate` | Validate raw Suricata rule syntax |
| `GET` | `/api/v1/system/metrics` | Retrieve real-time CPU, RAM, Disk, and Network stats |

## Sample Request: Create Rule
`POST /api/v1/rules`
```json
{
  "action": "alert",
  "protocol": "tcp",
  "src_ip": "$EXTERNAL_NET",
  "src_port": "any",
  "dest_ip": "$HOME_NET",
  "dest_port": "80",
  "msg": "SENTINEL-NIDS Custom Web Attack Probe",
  "classtype": "web-application-attack"
}
```
