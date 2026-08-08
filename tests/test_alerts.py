import pytest
from backend.services.mitre_service import MitreService
from backend.services.elastic_service import ElasticService
from backend.services.alert_service import AlertService

def test_alert_parsing_and_mitre_mapping(tmp_path):
    log_file = tmp_path / "eve.json"
    mapping_file = tmp_path / "mitre.json"

    # Mock MITRE JSON
    mapping_file.write_text('{"class_mappings": {"suspicious-login": {"tactic": "Credential Access", "technique_id": "T1110"}}}')

    # Mock eve.json
    log_file.write_text('{"timestamp": "2026-08-01T10:00:00.000+0000", "flow_id": 12345, "event_type": "alert", "src_ip": "10.0.0.1", "src_port": 1234, "dest_ip": "192.168.1.1", "dest_port": 22, "proto": "TCP", "alert": {"signature": "Test SSH Alert", "signature_id": 1000007, "category": "suspicious-login", "severity": 1}}\n')

    mitre_service = MitreService(str(mapping_file))
    elastic_service = ElasticService(enabled=False, hosts="", index="")
    alert_service = AlertService(str(log_file), mitre_service, elastic_service)

    alerts = alert_service.get_raw_alerts()
    assert len(alerts) == 1
    assert alerts[0].signature == "Test SSH Alert"
    assert alerts[0].mitre_technique_id == "T1110"
    assert alerts[0].mitre_tactic == "Credential Access"

def test_alert_analytics_calculation(tmp_path):
    log_file = tmp_path / "eve.json"
    mapping_file = tmp_path / "mitre.json"
    mapping_file.write_text('{}')

    log_file.write_text(
        '{"timestamp": "2026-08-01T10:00:00", "flow_id": 1, "event_type": "alert", "src_ip": "10.0.0.1", "dest_ip": "192.168.1.10", "proto": "TCP", "alert": {"signature": "Sig 1", "signature_id": 1, "category": "test", "severity": 1}}\n'
        '{"timestamp": "2026-08-01T10:01:00", "flow_id": 2, "event_type": "alert", "src_ip": "10.0.0.1", "dest_ip": "192.168.1.10", "proto": "UDP", "alert": {"signature": "Sig 2", "signature_id": 2, "category": "test", "severity": 2}}\n'
    )

    mitre_service = MitreService(str(mapping_file))
    elastic_service = ElasticService(enabled=False, hosts="", index="")
    alert_service = AlertService(str(log_file), mitre_service, elastic_service)

    analytics = alert_service.get_analytics()
    assert analytics["total_alerts"] == 2
    assert analytics["severity_distribution"][1] == 1
    assert analytics["severity_distribution"][2] == 1
    assert analytics["top_attackers"][0]["ip"] == "10.0.0.1"
