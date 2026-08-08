import os
import json
import pytest
from backend.app import create_app
from backend.config import Config

def test_end_to_end_logging_pipeline(tmp_path):
    """End-to-end test verifying Generator -> EVE Log -> AlertService -> API -> Dashboard pipeline."""
    # 1. Verify single source of truth path configured in Config
    eve_log_path = Config.SURICATA_EVE_LOG_PATH
    assert os.path.exists(eve_log_path)

    # 2. Simulate Alert Generator writing to SURICATA_EVE_LOG_PATH
    sample_alert = {
        "timestamp": "2026-08-01T11:50:00.000+0000",
        "flow_id": 9998887776665,
        "in_iface": "eth0",
        "event_type": "alert",
        "src_ip": "10.10.10.10",
        "src_port": 55555,
        "dest_ip": "192.168.1.1",
        "dest_port": 80,
        "proto": "TCP",
        "alert": {
            "action": "allowed",
            "gid": 1,
            "signature_id": 1000010,
            "rev": 1,
            "signature": "E2E TEST SQL Injection Alert",
            "category": "web-application-attack",
            "severity": 1
        },
        "payload_printable": "GET /test?id=1' UNION SELECT 1-- HTTP/1.1"
    }

    with open(eve_log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(sample_alert) + "\n")

    # 3. Initialize Flask App & Test Client (AlertService loads from Config.SURICATA_EVE_LOG_PATH)
    app = create_app()
    with app.test_client() as client:
        # Authenticate admin session
        client.post("/login", data={"username": "admin", "password": "admin123"})

        # 4. Verify API response (/api/v1/alerts)
        api_res = client.get("/api/v1/alerts?signature=E2E")
        assert api_res.status_code == 200
        json_data = api_res.get_json()
        assert json_data["count"] >= 1
        matched = [a for a in json_data["alerts"] if a["flow_id"] == 9998887776665]
        assert len(matched) >= 1
        assert matched[0]["signature"] == "E2E TEST SQL Injection Alert"
        assert matched[0]["mitre"]["technique_id"] == "T1190"

        # 5. Verify Dashboard view renders the alert
        dash_res = client.get("/")
        assert dash_res.status_code == 200
        assert b"E2E TEST SQL Injection Alert" in dash_res.data or b"9998887776665" in dash_res.data or b"10.10.10.10" in dash_res.data
