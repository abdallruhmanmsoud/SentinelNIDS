import os
from flask import Flask
from backend.config import Config
from backend.utils.logger import get_logger

# Import Services
from backend.services.mitre_service import MitreService
from backend.services.elastic_service import ElasticService
from backend.services.suricata_service import SuricataService
from backend.services.rule_service import RuleService
from backend.services.alert_service import AlertService
from backend.services.system_service import SystemService
from backend.services.report_service import ReportService

# Import Blueprints
from backend.blueprints.auth import auth_bp
from backend.blueprints.dashboard import dashboard_bp
from backend.blueprints.alerts import alerts_bp
from backend.blueprints.analytics import analytics_bp
from backend.blueprints.rules import rules_bp
from backend.blueprints.system import system_bp
from backend.blueprints.reports import reports_bp
from backend.blueprints.api import api_bp

logger = get_logger("SentinelNIDSApp")

def create_app(config_class=Config) -> Flask:
    """Application factory for SentinelNIDS Flask platform."""
    template_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "templates")
    static_dir = os.path.join(os.path.dirname(__file__), "..", "frontend", "static")

    app = Flask(
        __name__,
        template_folder=template_dir,
        static_folder=static_dir
    )
    app.config.from_object(config_class)

    # Initialize Services
    mitre_service = MitreService(app.config["MITRE_MAPPING_PATH"])
    elastic_service = ElasticService(
        enabled=app.config["ELASTICSEARCH_ENABLED"],
        hosts=app.config["ELASTICSEARCH_HOSTS"],
        index=app.config["ELASTICSEARCH_INDEX"]
    )
    suricata_service = SuricataService(
        socket_path=app.config["SURICATA_SOCKET_PATH"],
        rules_path=app.config["SURICATA_RULES_PATH"]
    )
    rule_service = RuleService(app.config["SURICATA_RULES_PATH"])
    alert_service = AlertService(
        log_path=app.config["SURICATA_EVE_LOG_PATH"],
        mitre_service=mitre_service,
        elastic_service=elastic_service
    )
    system_service = SystemService(
        suricata_service=suricata_service,
        elastic_service=elastic_service
    )
    report_service = ReportService(alert_service=alert_service)

    # Attach Services to app extensions dict for clean modular access
    app.extensions["mitre_service"] = mitre_service
    app.extensions["elastic_service"] = elastic_service
    app.extensions["suricata_service"] = suricata_service
    app.extensions["rule_service"] = rule_service
    app.extensions["alert_service"] = alert_service
    app.extensions["system_service"] = system_service
    app.extensions["report_service"] = report_service

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(alerts_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(rules_bp)
    app.register_blueprint(system_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(api_bp)

    logger.info("SentinelNIDS Flask application initialized successfully.")
    return app

if __name__ == "__main__":
    app = create_app()
    host = app.config.get("HOST", "0.0.0.0")
    port = app.config.get("PORT", 5000)
    debug = app.config.get("DEBUG", False)
    
    print(f"==================================================")
    print(f" 🛡️  SentinelNIDS - Enterprise Intrusion System")
    print(f" Running on http://{host}:{port}")
    print(f" Default Login: admin / admin123")
    print(f"==================================================")
    
    app.run(host=host, port=port, debug=debug)
