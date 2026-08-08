import os
import pytest
from backend.services.suricata_service import SuricataService
from backend.config import Config

def test_suricata_socket_configuration():
    """Verify Suricata socket configuration is defined correctly."""
    assert Config.SURICATA_SOCKET_PATH == "/var/run/suricata/suricata-command.socket"

def test_suricata_service_status():
    """Verify SuricataService reports status accurately."""
    service = SuricataService(
        socket_path=Config.SURICATA_SOCKET_PATH,
        rules_path=Config.SURICATA_RULES_PATH
    )
    status = service.get_status()
    assert "status" in status
    assert "socket_connected" in status
    assert status["rules_file"] == Config.SURICATA_RULES_PATH

def test_suricata_service_reload_offline():
    """Verify SuricataService reload_rules reports failure when socket is offline."""
    non_existent_socket = "/tmp/non_existent_suricata_socket.socket"
    service = SuricataService(
        socket_path=non_existent_socket,
        rules_path=Config.SURICATA_RULES_PATH
    )
    success, msg = service.reload_rules()
    # When socket is offline, reload_rules must return False
    assert success is False
    assert "Rule reload failed" in msg or "offline" in msg
