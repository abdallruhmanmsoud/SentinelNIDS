import json
import os
from typing import List, Dict, Any, Optional
from backend.models.dataclasses import Alert
from backend.services.mitre_service import MitreService
from backend.services.elastic_service import ElasticService
from backend.utils.logger import get_logger

logger = get_logger("AlertService")

class AlertService:
    """Service to parse, search, filter, and aggregate Suricata NIDS alerts."""

    def __init__(self, log_path: str, mitre_service: MitreService, elastic_service: ElasticService):
        self.log_path = log_path
        self.mitre_service = mitre_service
        self.elastic_service = elastic_service

    def get_raw_alerts(self, limit: int = 1000) -> List[Alert]:
        """Reads eve.json (or falls back to ES) and parses into Alert dataclass instances."""
        alerts = []

        if not os.path.exists(self.log_path):
            logger.warning(f"Suricata log file not found at {self.log_path}")
            return alerts

        try:
            with open(self.log_path, "r", encoding="utf-8") as f:
                lines = f.readlines()

            # Process most recent lines first
            for line in reversed(lines):
                if len(alerts) >= limit:
                    break

                line = line.strip()
                if not line:
                    continue

                try:
                    event = json.loads(line)
                    if event.get("event_type") == "alert" and "alert" in event:
                        alert_obj = self._parse_event_to_alert(event)
                        if alert_obj:
                            alerts.append(alert_obj)
                except json.JSONDecodeError:
                    continue
        except Exception as e:
            logger.error(f"Error reading eve.json alert file: {e}")

        return alerts

    def _parse_event_to_alert(self, event: Dict[str, Any]) -> Alert:
        """Parses a single JSON event dict into an Alert object enriched with MITRE data."""
        alert_info = event.get("alert", {})
        category = alert_info.get("category", "unknown")
        sid = alert_info.get("signature_id", 0)

        # Retrieve MITRE ATT&CK Mapping
        mitre_data = self.mitre_service.map_alert(category, sid)

        return Alert(
            timestamp=event.get("timestamp", ""),
            flow_id=event.get("flow_id", 0),
            src_ip=event.get("src_ip", "0.0.0.0"),
            src_port=event.get("src_port", 0),
            dest_ip=event.get("dest_ip", "0.0.0.0"),
            dest_port=event.get("dest_port", 0),
            proto=event.get("proto", "TCP").upper(),
            signature=alert_info.get("signature", "Unknown Alert"),
            signature_id=sid,
            category=category,
            severity=alert_info.get("severity", 3),
            action=alert_info.get("action", "allowed"),
            payload=event.get("payload_printable", ""),
            mitre_tactic=mitre_data.get("tactic"),
            mitre_technique_id=mitre_data.get("technique_id"),
            mitre_technique_name=mitre_data.get("technique_name"),
            mitre_remediation=mitre_data.get("remediation")
        )

    def search_alerts(
        self,
        query_ip: Optional[str] = None,
        query_port: Optional[int] = None,
        query_proto: Optional[str] = None,
        query_rule_id: Optional[int] = None,
        query_signature: Optional[str] = None,
        query_severity: Optional[int] = None,
        query_technique: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Filters alerts based on user criteria."""
        all_alerts = [a.to_dict() for a in self.get_raw_alerts(limit=2000)]
        results = []

        for a in all_alerts:
            if query_ip and (query_ip.lower() not in a["src_ip"].lower() and query_ip.lower() not in a["dest_ip"].lower()):
                continue
            if query_port and (query_port != a["src_port"] and query_port != a["dest_port"]):
                continue
            if query_proto and (query_proto.upper() != a["proto"].upper()):
                continue
            if query_rule_id and (query_rule_id != a["signature_id"]):
                continue
            if query_signature and (query_signature.lower() not in a["signature"].lower()):
                continue
            if query_severity and (query_severity != a["severity"]):
                continue
            if query_technique and (query_technique.lower() not in a["mitre"]["technique_id"].lower() and query_technique.lower() not in a["mitre"]["technique_name"].lower()):
                continue

            results.append(a)

            if len(results) >= limit:
                break

        return results

    def get_alert_by_flow_id(self, flow_id: int) -> Optional[Dict[str, Any]]:
        """Finds a specific alert by flow_id."""
        for alert in self.get_raw_alerts(limit=2000):
            if alert.flow_id == flow_id:
                return alert.to_dict()
        return None

    def get_analytics(self) -> Dict[str, Any]:
        """Generates real-time threat intelligence analytics and statistics."""
        alerts = [a.to_dict() for a in self.get_raw_alerts(limit=2000)]

        total_alerts = len(alerts)
        severity_counts = {1: 0, 2: 0, 3: 0}
        proto_counts = {}
        top_attackers = {}
        top_victims = {}
        top_rules = {}
        category_counts = {}

        for a in alerts:
            sev = a.get("severity", 3)
            severity_counts[sev] = severity_counts.get(sev, 0) + 1

            proto = a.get("proto", "TCP")
            proto_counts[proto] = proto_counts.get(proto, 0) + 1

            src = a.get("src_ip")
            if src:
                top_attackers[src] = top_attackers.get(src, 0) + 1

            dst = a.get("dest_ip")
            if dst:
                top_victims[dst] = top_victims.get(dst, 0) + 1

            sig = a.get("signature")
            if sig:
                top_rules[sig] = top_rules.get(sig, 0) + 1

            cat = a.get("category")
            if cat:
                category_counts[cat] = category_counts.get(cat, 0) + 1

        # Sort top rankings
        sorted_attackers = sorted(top_attackers.items(), key=lambda x: x[1], reverse=True)[:5]
        sorted_victims = sorted(top_victims.items(), key=lambda x: x[1], reverse=True)[:5]
        sorted_rules = sorted(top_rules.items(), key=lambda x: x[1], reverse=True)[:5]

        return {
            "total_alerts": total_alerts,
            "severity_distribution": severity_counts,
            "protocol_distribution": proto_counts,
            "category_distribution": category_counts,
            "top_attackers": [{"ip": k, "count": v} for k, v in sorted_attackers],
            "top_victims": [{"ip": k, "count": v} for k, v in sorted_victims],
            "top_rules": [{"rule": k, "count": v} for k, v in sorted_rules]
        }
