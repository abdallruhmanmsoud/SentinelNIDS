from flask import Blueprint, render_template, current_app
from backend.utils.decorators import login_required

analytics_bp = Blueprint("analytics", __name__)

@analytics_bp.route("/analytics")
@login_required
def analytics_view():
    """Renders comprehensive SOC Threat Intelligence Analytics view."""
    alert_service = current_app.extensions["alert_service"]
    analytics = alert_service.get_analytics()
    return render_template("analytics.html", analytics=analytics)
