import re
import os
from typing import List, Dict, Any, Optional
from backend.models.dataclasses import SuricataRule
from backend.utils.validators import validate_suricata_rule_syntax
from backend.utils.logger import get_logger

logger = get_logger("RuleService")

class RuleService:
    """Service to parse, validate, create, update, and toggle Suricata rules."""

    def __init__(self, rules_file_path: str):
        self.rules_file_path = rules_file_path

    def get_all_rules(self) -> List[Dict[str, Any]]:
        """Reads custom.rules and returns list of parsed rule objects."""
        if not os.path.exists(self.rules_file_path):
            logger.warning(f"Rules file not found at {self.rules_file_path}")
            return []

        rules = []
        with open(self.rules_file_path, "r", encoding="utf-8") as f:
            for line_idx, line in enumerate(f, start=1):
                raw = line.strip()
                if not raw:
                    continue

                enabled = not raw.startswith("#")
                clean_line = raw.lstrip("#").strip()

                parsed = self._parse_rule_string(clean_line, raw, enabled)
                if parsed:
                    rules.append(parsed.to_dict())

        return rules

    def _parse_rule_string(self, rule_str: str, raw_line: str, enabled: bool) -> Optional[SuricataRule]:
        """Regex helper to parse standard Suricata rule fields."""
        pattern = r'^(alert|drop|pass|reject)\s+(\w+)\s+(\S+)\s+(\S+)\s+(->|<-|<>)\s+(\S+)\s+(\S+)\s*\((.+)\)$'
        match = re.match(pattern, rule_str, re.IGNORECASE)
        if not match:
            return None

        action, proto, src_ip, src_port, direction, dest_ip, dest_port, options_str = match.groups()

        msg = "Custom Rule"
        msg_match = re.search(r'msg:\s*"([^"]+)"', options_str)
        if msg_match:
            msg = msg_match.group(1)

        sid = 1000000
        sid_match = re.search(r'sid:\s*(\d+)', options_str)
        if sid_match:
            sid = int(sid_match.group(1))

        rev = 1
        rev_match = re.search(r'rev:\s*(\d+)', options_str)
        if rev_match:
            rev = int(rev_match.group(1))

        classtype = "misc-activity"
        class_match = re.search(r'classtype:\s*([\w-]+)', options_str)
        if class_match:
            classtype = class_match.group(1)

        return SuricataRule(
            action=action,
            protocol=proto.upper(),
            src_ip=src_ip,
            src_port=src_port,
            direction=direction,
            dest_ip=dest_ip,
            dest_port=dest_port,
            msg=msg,
            sid=sid,
            rev=rev,
            classtype=classtype,
            raw_rule=raw_line,
            enabled=enabled
        )

    def add_rule(self, action: str, protocol: str, src_ip: str, src_port: str,
                 dest_ip: str, dest_port: str, msg: str, classtype: str, sid: Optional[int] = None) -> tuple[bool, str]:
        """Creates and appends a new rule to the rules file."""
        if not sid:
            existing = self.get_all_rules()
            sids = [r["sid"] for r in existing]
            sid = max(sids) + 1 if sids else 1000016

        new_rule_str = (
            f'{action.lower()} {protocol.lower()} {src_ip} {src_port} -> {dest_ip} {dest_port} '
            f'(msg:"{msg}"; classtype:{classtype}; sid:{sid}; rev:1;)'
        )

        valid, err_msg = validate_suricata_rule_syntax(new_rule_str)
        if not valid:
            return False, f"Rule syntax invalid: {err_msg}"

        try:
            with open(self.rules_file_path, "a", encoding="utf-8") as f:
                f.write(f"\n# User Added Rule - SID {sid}\n{new_rule_str}\n")
            logger.info(f"Added new rule with SID {sid}")
            return True, f"Rule SID {sid} successfully added"
        except Exception as e:
            logger.error(f"Failed to add rule: {e}")
            return False, str(e)

    def toggle_rule(self, sid: int) -> tuple[bool, str]:
        """Enables or disables a rule by adding/removing '#' prefix."""
        if not os.path.exists(self.rules_file_path):
            return False, "Rules file not found"

        lines = []
        modified = False
        new_state = False

        with open(self.rules_file_path, "r", encoding="utf-8") as f:
            for line in f:
                if f"sid:{sid}" in line:
                    modified = True
                    if line.strip().startswith("#"):
                        # Enable
                        lines.append(line.lstrip("#").strip() + "\n")
                        new_state = True
                    else:
                        # Disable
                        lines.append("# " + line.strip() + "\n")
                        new_state = False
                else:
                    lines.append(line)

        if modified:
            with open(self.rules_file_path, "w", encoding="utf-8") as f:
                f.writelines(lines)
            state_str = "enabled" if new_state else "disabled"
            return True, f"Rule SID {sid} has been {state_str}"

        return False, f"Rule SID {sid} not found"

    def delete_rule(self, sid: int) -> tuple[bool, str]:
        """Deletes a rule by SID from the rules file."""
        if not os.path.exists(self.rules_file_path):
            return False, "Rules file not found"

        lines = []
        deleted = False
        with open(self.rules_file_path, "r", encoding="utf-8") as f:
            for line in f:
                if f"sid:{sid}" in line:
                    deleted = True
                    continue
                lines.append(line)

        if deleted:
            with open(self.rules_file_path, "w", encoding="utf-8") as f:
                f.writelines(lines)
            return True, f"Rule SID {sid} deleted successfully"

        return False, f"Rule SID {sid} not found"
