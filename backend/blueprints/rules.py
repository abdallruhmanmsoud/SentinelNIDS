from flask import Blueprint, render_template, current_app
from backend.utils.decorators import login_required

rules_bp = Blueprint("rules", __name__)

@rules_bp.route("/rules")
@login_required
def rules_view():
    """Renders Suricata Rule Management interface."""
    rule_service = current_app.extensions["rule_service"]
    rules = rule_service.get_all_rules()
    return render_template("rules.html", rules=rules)
