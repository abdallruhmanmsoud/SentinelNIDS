from backend.utils.validators import validate_suricata_rule_syntax, is_valid_ip

def test_suricata_rule_syntax_validator():
    valid_rule = 'alert tcp $EXTERNAL_NET any -> $HOME_NET 80 (msg:"SENTINEL-NIDS SQL Injection"; classtype:web-application-attack; sid:1000010; rev:1;)'
    valid, msg = validate_suricata_rule_syntax(valid_rule)
    assert valid is True

    invalid_rule = 'alert tcp missing options'
    valid, msg = validate_suricata_rule_syntax(invalid_rule)
    assert valid is False

def test_ip_validator():
    assert is_valid_ip("192.168.1.1") is True
    assert is_valid_ip("10.0.0.0/24") is True
    assert is_valid_ip("any") is True
    assert is_valid_ip("invalid_ip_string") is False
