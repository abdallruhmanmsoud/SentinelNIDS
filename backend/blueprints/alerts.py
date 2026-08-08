from flask import Blueprint, render_template, request, jsonify, current_app
from backend.utils.decorators import login_required

alerts_bp = Blueprint("alerts", __name__)

@alerts_bp.route("/alerts")
@login_required
def list_alerts():
    """Renders the Live Alerts view page with search filters."""
    return render_template("alerts.html")

@alerts_bp.route("/alerts/<int:flow_id>")
@login_required
def alert_detail(flow_id: int):
    """Renders detailed forensic view for a specific alert flow ID."""
    alert_service = current_app.extensions["alert_service"]
    alert = alert_service.get_alert_by_flow_id(flow_id)

    if not alert:
        # Fallback if alert flow_id is missing or from live stream
        alerts = alert_service.get_raw_alerts(limit=1)
        alert = alerts[0].to_dict() if alerts else None

    return render_template("alert_detail.html", alert=alert)
