import re
import ipaddress

def is_valid_ip(ip_str: str) -> bool:
    """Validates an IPv4 or IPv6 address string or CIDR notation."""
    if not ip_str or ip_str in ["any", "$HOME_NET", "$EXTERNAL_NET"]:
        return True
    try:
        if "/" in ip_str:
            ipaddress.ip_network(ip_str, strict=False)
        else:
            ipaddress.ip_address(ip_str)
        return True
    except ValueError:
        return False

def validate_suricata_rule_syntax(rule_str: str) -> tuple[bool, str]:
    """Validates basic syntax structure of a Suricata rule line."""
    rule = rule_str.strip()
    if not rule or rule.startswith("#"):
        return True, "Comment or empty line"

    # Regex matching basic Suricata rule header
    # e.g., alert tcp $EXTERNAL_NET any -> $HOME_NET 22 (msg:"..."; sid:10001; ...)
    pattern = r'^(alert|drop|pass|reject)\s+(ip|tcp|udp|icmp|http|dns|smb)\s+\S+\s+\S+\s+(->|<-|<>)\s+\S+\s+\S+\s*\((.+)\)$'
    match = re.match(pattern, rule, re.IGNORECASE)
    if not match:
        return False, "Rule format invalid. Expected: <action> <proto> <src_ip> <src_port> -> <dest_ip> <dest_port> (options;)"

    options = match.group(4)
    if "msg:" not in options:
        return False, "Missing 'msg:' option in rule"
    if "sid:" not in options:
        return False, "Missing 'sid:' option in rule"

    return True, "Rule syntax valid"
