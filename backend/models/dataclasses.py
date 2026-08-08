from dataclasses import dataclass, field
from typing import Optional, Dict, Any

@dataclass
class Alert:
    """Dataclass representing a parsed Suricata Alert event."""
    timestamp: str
    flow_id: int
    src_ip: str
    src_port: int
    dest_ip: str
    dest_port: int
    proto: str
    signature: str
    signature_id: int
    category: str
    severity: int
    action: str = "allowed"
    payload: str = ""
    mitre_tactic: Optional[str] = "Reconnaissance"
    mitre_technique_id: Optional[str] = "T1046"
    mitre_technique_name: Optional[str] = "Network Service Discovery"
    mitre_remediation: Optional[str] = "Inspect network activity and block suspicious IP."

    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "flow_id": self.flow_id,
            "src_ip": self.src_ip,
            "src_port": self.src_port,
            "dest_ip": self.dest_ip,
            "dest_port": self.dest_port,
            "proto": self.proto,
            "signature": self.signature,
            "signature_id": self.signature_id,
            "category": self.category,
            "severity": self.severity,
            "action": self.action,
            "payload": self.payload,
            "mitre": {
                "tactic": self.mitre_tactic,
                "technique_id": self.mitre_technique_id,
                "technique_name": self.mitre_technique_name,
                "remediation": self.mitre_remediation
            }
        }

@dataclass
class SuricataRule:
    """Dataclass representing a Suricata IDS rule."""
    action: str
    protocol: str
    src_ip: str
    src_port: str
    direction: str
    dest_ip: str
    dest_port: str
    msg: str
    sid: int
    rev: int
    classtype: str
    raw_rule: str
    enabled: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "action": self.action,
            "protocol": self.protocol,
            "src_ip": self.src_ip,
            "src_port": self.src_port,
            "direction": self.direction,
            "dest_ip": self.dest_ip,
            "dest_port": self.dest_port,
            "msg": self.msg,
            "sid": self.sid,
            "rev": self.rev,
            "classtype": self.classtype,
            "raw_rule": self.raw_rule,
            "enabled": self.enabled
        }
