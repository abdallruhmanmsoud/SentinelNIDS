import psutil
import time
from typing import Dict, Any
from backend.services.suricata_service import SuricataService
from backend.services.elastic_service import ElasticService
from backend.utils.logger import get_logger

logger = get_logger("SystemService")

class SystemService:
    """Service to monitor host system performance metrics and NIDS component health."""

    def __init__(self, suricata_service: SuricataService, elastic_service: ElasticService):
        self.suricata_service = suricata_service
        self.elastic_service = elastic_service

    def get_system_metrics(self) -> Dict[str, Any]:
        """Collects CPU, RAM, Disk, and Network I/O metrics using psutil."""
        cpu_percent = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        net = psutil.net_io_counters()

        suricata_status = self.suricata_service.get_status()
        elastic_connected = self.elastic_service.is_connected()

        # Check Filebeat process
        filebeat_running = any(
            "filebeat" in proc.info.get("name", "").lower()
            for proc in psutil.process_iter(attrs=["name"])
        )

        return {
            "timestamp": int(time.time()),
            "cpu": {
                "usage_percent": cpu_percent,
                "cores": psutil.cpu_count(logical=True)
            },
            "memory": {
                "usage_percent": mem.percent,
                "total_mb": round(mem.total / (1024 * 1024), 2),
                "used_mb": round(mem.used / (1024 * 1024), 2),
                "free_mb": round(mem.free / (1024 * 1024), 2)
            },
            "disk": {
                "usage_percent": disk.percent,
                "total_gb": round(disk.total / (1024 * 1024 * 1024), 2),
                "free_gb": round(disk.free / (1024 * 1024 * 1024), 2)
            },
            "network": {
                "bytes_sent_mb": round(net.bytes_sent / (1024 * 1024), 2),
                "bytes_recv_mb": round(net.bytes_recv / (1024 * 1024), 2),
                "packets_sent": net.packets_sent,
                "packets_recv": net.packets_recv
            },
            "services": {
                "flask_dashboard": "healthy",
                "suricata": suricata_status["status"],
                "elasticsearch": "connected" if elastic_connected else "disconnected",
                "filebeat": "running" if filebeat_running else "stopped"
            }
        }
