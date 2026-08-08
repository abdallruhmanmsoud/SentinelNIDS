import os
import subprocess
import socket
from typing import Dict, Any
from backend.utils.logger import get_logger

logger = get_logger("SuricataService")

class SuricataService:
    """Service to monitor and manage Suricata engine status and sockets."""

    def __init__(self, socket_path: str, rules_path: str):
        self.socket_path = socket_path
        self.rules_path = rules_path

    def get_status(self) -> Dict[str, Any]:
        """Checks if Suricata process is running and responsive."""
        is_running = False
        pid = None

        try:
            # Check Linux process list using pgrep or psutil
            output = subprocess.check_output(["pgrep", "-x", "suricata"]).decode("utf-8").strip()
            if output:
                is_running = True
                pid = output.split("\n")[0]
        except Exception:
            # Fallback if pgrep is not available or returns exit code 1
            is_running = False

        return {
            "status": "running" if is_running else "stopped",
            "pid": pid,
            "socket_connected": os.path.exists(self.socket_path),
            "rules_file": self.rules_path,
            "rules_exists": os.path.exists(self.rules_path)
        }

    def execute_command(self, command: str) -> tuple[bool, str]:
        """Sends a JSON command frame to the Suricata unix command socket."""
        if hasattr(socket, "AF_UNIX") and os.path.exists(self.socket_path):
            try:
                client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                client.connect(self.socket_path)
                client.sendall(b'{"version": "0.1"}\n')
                client.recv(1024)
                cmd_json = f'{{"command": "{command}"}}\n'.encode("utf-8")
                client.sendall(cmd_json)
                resp = client.recv(2048).decode("utf-8")
                client.close()
                return True, resp
            except Exception as e:
                logger.error(f"Socket execution failed for command '{command}': {e}")
                return False, str(e)
        
        # CLI fallback via suricatasc
        try:
            res = subprocess.run(["suricatasc", "-c", command], capture_output=True, text=True, timeout=5)
            if res.returncode == 0:
                return True, res.stdout
            return False, res.stderr or f"suricatasc '{command}' failed"
        except Exception as e:
            return False, f"Command execution error: {str(e)}"

    def reload_rules(self) -> tuple[bool, str]:
        """Triggers a Suricata rule reload via suricatasc unix socket or CLI."""
        success, resp = self.execute_command("reload-rules")
        if success:
            return True, f"Suricata rule reload response: {resp}"
        return False, f"Rule reload failed. Engine offline or socket unavailable: {resp}"
