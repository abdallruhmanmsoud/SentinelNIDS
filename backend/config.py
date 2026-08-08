import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

class Config:
    """SentinelNIDS Base Configuration Class."""
    BASE_DIR = BASE_DIR
    SECRET_KEY = os.getenv("SECRET_KEY", "sentinelnids_secure_random_secret_key_2026")
    FLASK_ENV = os.getenv("FLASK_ENV", "production")
    DEBUG = os.getenv("FLASK_DEBUG", "0") in ["1", "true", "True"]
    PORT = int(os.getenv("PORT", 5000))
    HOST = os.getenv("HOST", "0.0.0.0")

    # Admin Auth Credentials (Default: admin / admin123)
    ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
    # Werkzeug hashed password for "admin123"
    ADMIN_PASSWORD_HASH = os.getenv(
        "ADMIN_PASSWORD_HASH",
        "pbkdf2:sha256:600000$c1n2K9...$8fd2e5fb7dfbcf6565140d7c04104d47ad98ee9d4db2f8c6b3e8e20e8b2b95b8"
    )

    # Suricata File & Socket Paths
    _raw_eve_path = os.getenv("SURICATA_EVE_LOG_PATH", "logs/eve.json")
    SURICATA_EVE_LOG_PATH = _raw_eve_path if os.path.isabs(_raw_eve_path) else os.path.abspath(os.path.join(BASE_DIR, _raw_eve_path))
    
    # Ensure log directory and file exist automatically
    os.makedirs(os.path.dirname(SURICATA_EVE_LOG_PATH), exist_ok=True)
    if not os.path.exists(SURICATA_EVE_LOG_PATH):
        open(SURICATA_EVE_LOG_PATH, "a").close()

    _raw_rules_path = os.getenv("SURICATA_RULES_PATH", "rules/custom.rules")
    SURICATA_RULES_PATH = _raw_rules_path if os.path.isabs(_raw_rules_path) else os.path.abspath(os.path.join(BASE_DIR, _raw_rules_path))

    SURICATA_SOCKET_PATH = os.getenv(
        "SURICATA_SOCKET_PATH",
        "/var/run/suricata/suricata-command.socket"
    )
    MITRE_MAPPING_PATH = os.path.join(BASE_DIR, "rules", "mitre_mapping.json")

    # Elasticsearch Configuration
    ELASTICSEARCH_ENABLED = os.getenv("ELASTICSEARCH_ENABLED", "false").lower() in ["true", "1"]
    ELASTICSEARCH_HOSTS = os.getenv("ELASTICSEARCH_HOSTS", "http://localhost:9200")
    ELASTICSEARCH_INDEX = os.getenv("ELASTICSEARCH_INDEX", "sentinelnids-alerts")

    # System & Memory Limits
    MAX_ALERTS_IN_MEMORY = int(os.getenv("MAX_ALERTS_IN_MEMORY", 2000))
