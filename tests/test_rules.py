import pytest
from backend.services.rule_service import RuleService

def test_rule_add_toggle_delete(tmp_path):
    rules_file = tmp_path / "custom.rules"
    rules_file.write_text('alert tcp $EXTERNAL_NET any -> $HOME_NET 22 (msg:"Test SSH Rule"; classtype:suspicious-login; sid:1000001; rev:1;)\n')

    rule_service = RuleService(str(rules_file))

    # 1. Get all rules
    rules = rule_service.get_all_rules()
    assert len(rules) == 1
    assert rules[0]["sid"] == 1000001
    assert rules[0]["enabled"] is True

    # 2. Add rule
    success, msg = rule_service.add_rule(
        action="alert", protocol="udp", src_ip="any", src_port="any",
        dest_ip="$HOME_NET", dest_port="53", msg="Test DNS Rule", classtype="bad-unknown", sid=1000002
    )
    assert success is True
    rules = rule_service.get_all_rules()
    assert len(rules) == 2

    # 3. Toggle rule
    success, msg = rule_service.toggle_rule(1000001)
    assert success is True
    rules = rule_service.get_all_rules()
    target = [r for r in rules if r["sid"] == 1000001][0]
    assert target["enabled"] is False

    # 4. Delete rule
    success, msg = rule_service.delete_rule(1000001)
    assert success is True
    rules = rule_service.get_all_rules()
    assert len(rules) == 1
    assert rules[0]["sid"] == 1000002
