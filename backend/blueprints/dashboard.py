from flask import Blueprint, render_template, current_app
from backend.utils.decorators import login_required

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/")
@login_required
def index():
    """Renders primary executive SOC dashboard overview page."""
    alert_service = current_app.extensions["alert_service"]
    analytics = alert_service.get_analytics()
    latest_alerts = alert_service.get_raw_alerts(limit=10)
    
    return render_template(
        "dashboard.html",
        analytics=analytics,
        latest_alerts=[a.to_dict() for a in latest_alerts]
    )

@dashboard_bp.route("/about")
@login_required
def about():
    """Renders about page with architecture documentation and metadata."""
    return render_template("about.html")
