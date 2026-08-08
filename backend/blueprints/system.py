from flask import Blueprint, render_template, current_app
from backend.utils.decorators import login_required

system_bp = Blueprint("system", __name__)

@system_bp.route("/system")
@login_required
def system_health_view():
    """Renders real-time system performance and component status view."""
    system_service = current_app.extensions["system_service"]
    metrics = system_service.get_system_metrics()
    return render_template("system.html", metrics=metrics)

@system_bp.route("/settings")
@login_required
def settings_view():
    """Renders application settings and path configurations."""
    return render_template("settings.html")
