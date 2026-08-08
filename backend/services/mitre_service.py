import json
import os
from typing import Dict, Any
from backend.utils.logger import get_logger

logger = get_logger("MitreService")

class MitreService:
    """Service for mapping Suricata alerts to MITRE ATT&CK Framework."""

    def __init__(self, mapping_file_path: str):
        self.mapping_file_path = mapping_file_path
        self.mappings: Dict[str, Any] = {}
        self.load_mappings()

    def load_mappings(self):
        """Loads MITRE ATT&CK mappings from JSON configuration."""
        if os.path.exists(self.mapping_file_path):
            try:
                with open(self.mapping_file_path, "r") as f:
                    self.mappings = json.load(f)
                logger.info(f"Loaded MITRE ATT&CK mapping rules from {self.mapping_file_path}")
            except Exception as e:
                logger.error(f"Failed to load MITRE ATT&CK mapping file: {e}")
                self.mappings = {"class_mappings": {}, "sid_override": {}}
        else:
            logger.warning(f"MITRE mapping file not found at {self.mapping_file_path}")
            self.mappings = {"class_mappings": {}, "sid_override": {}}

    def map_alert(self, category: str, sid: int) -> Dict[str, str]:
        """Maps an alert's category and SID to MITRE ATT&CK metadata."""
        sid_str = str(sid)

        # Check explicit SID override first
        sid_overrides = self.mappings.get("sid_override", {})
        class_mappings = self.mappings.get("class_mappings", {})

        base_mapping = class_mappings.get(category, {
            "tactic": "Reconnaissance",
            "technique_id": "T1046",
            "technique_name": "Network Service Discovery",
            "description": "Adversary active scanning or discovery action.",
            "remediation": "Investigate host and restrict network perimeter."
        })

        if sid_str in sid_overrides:
            override = sid_overrides[sid_str]
            return {
                "tactic": base_mapping.get("tactic", "Discovery"),
                "technique_id": override.get("technique_id", base_mapping.get("technique_id")),
                "technique_name": override.get("technique_name", base_mapping.get("technique_name")),
                "description": base_mapping.get("description"),
                "remediation": base_mapping.get("remediation")
            }

        return base_mapping
