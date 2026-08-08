from flask import Blueprint, jsonify, request, current_app
from backend.utils.validators import validate_suricata_rule_syntax, is_valid_ip

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")

@api_bp.route("/health", methods=["GET"])
def health_check():
    """API Endpoint: System Health Check."""
    system_service = current_app.extensions["system_service"]
    metrics = system_service.get_system_metrics()
    return jsonify({
        "status": "ok",
        "service": "SentinelNIDS API",
        "version": "1.0.0",
        "metrics": metrics
    })

@api_bp.route("/alerts", methods=["GET"])
def get_alerts():
    """API Endpoint: Retrieve alerts with optional filtering."""
    alert_service = current_app.extensions["alert_service"]

    ip = request.args.get("ip")
    port = request.args.get("port", type=int)
    proto = request.args.get("proto")
    rule_id = request.args.get("rule_id", type=int)
    signature = request.args.get("signature")
    severity = request.args.get("severity", type=int)
    technique = request.args.get("technique")
    limit = request.args.get("limit", 100, type=int)

    alerts = alert_service.search_alerts(
        query_ip=ip,
        query_port=port,
        query_proto=proto,
        query_rule_id=rule_id,
        query_signature=signature,
        query_severity=severity,
        query_technique=technique,
        limit=limit
    )

    return jsonify({
        "count": len(alerts),
        "alerts": alerts
    })

@api_bp.route("/alerts/<int:flow_id>", methods=["GET"])
def get_alert_detail(flow_id: int):
    """API Endpoint: Get single alert details by flow ID."""
    alert_service = current_app.extensions["alert_service"]
    alert = alert_service.get_alert_by_flow_id(flow_id)
    if alert:
        return jsonify({"alert": alert})
    return jsonify({"error": "Alert not found"}), 404

@api_bp.route("/analytics", methods=["GET"])
def get_analytics():
    """API Endpoint: Retrieve SOC threat analytics and aggregations."""
    alert_service = current_app.extensions["alert_service"]
    analytics = alert_service.get_analytics()
    return jsonify({"analytics": analytics})

@api_bp.route("/rules", methods=["GET"])
def get_rules():
    """API Endpoint: Get list of Suricata custom rules."""
    rule_service = current_app.extensions["rule_service"]
    rules = rule_service.get_all_rules()
    return jsonify({"count": len(rules), "rules": rules})

@api_bp.route("/rules", methods=["POST"])
def add_rule():
    """API Endpoint: Add a new custom Suricata rule."""
    rule_service = current_app.extensions["rule_service"]
    suricata_service = current_app.extensions["suricata_service"]
    data = request.json or {}

    action = data.get("action", "alert")
    protocol = data.get("protocol", "tcp")
    src_ip = data.get("src_ip", "any")
    src_port = data.get("src_port", "any")
    dest_ip = data.get("dest_ip", "any")
    dest_port = data.get("dest_port", "any")
    msg = data.get("msg", "").strip()
    classtype = data.get("classtype", "misc-activity")

    if not msg:
        return jsonify({"error": "Rule message (msg) is required"}), 400

    if not is_valid_ip(src_ip) or not is_valid_ip(dest_ip):
        return jsonify({"error": "Invalid IP address or network range"}), 400

    success, msg_result = rule_service.add_rule(
        action=action, protocol=protocol, src_ip=src_ip, src_port=src_port,
        dest_ip=dest_ip, dest_port=dest_port, msg=msg, classtype=classtype
    )

    if success:
        suricata_service.reload_rules()
        return jsonify({"message": msg_result}), 201
    return jsonify({"error": msg_result}), 400

@api_bp.route("/rules/<int:sid>/toggle", methods=["POST"])
def toggle_rule(sid: int):
    """API Endpoint: Enable or disable a rule by SID."""
    rule_service = current_app.extensions["rule_service"]
    suricata_service = current_app.extensions["suricata_service"]
    success, msg = rule_service.toggle_rule(sid)
    if success:
        suricata_service.reload_rules()
        return jsonify({"message": msg})
    return jsonify({"error": msg}), 400

@api_bp.route("/rules/<int:sid>", methods=["DELETE"])
def delete_rule(sid: int):
    """API Endpoint: Delete a custom rule by SID."""
    rule_service = current_app.extensions["rule_service"]
    suricata_service = current_app.extensions["suricata_service"]
    success, msg = rule_service.delete_rule(sid)
    if success:
        suricata_service.reload_rules()
        return jsonify({"message": msg})
    return jsonify({"error": msg}), 400

@api_bp.route("/rules/reload", methods=["POST"])
def reload_rules():
    """API Endpoint: Trigger live Suricata rule reload."""
    suricata_service = current_app.extensions["suricata_service"]
    success, msg = suricata_service.reload_rules()
    return jsonify({"success": success, "message": msg})

@api_bp.route("/rules/validate", methods=["POST"])
def validate_rule():
    """API Endpoint: Validate raw Suricata rule syntax."""
    data = request.json or {}
    raw_rule = data.get("rule", "").strip()
    valid, msg = validate_suricata_rule_syntax(raw_rule)
    return jsonify({"valid": valid, "message": msg})

@api_bp.route("/system/metrics", methods=["GET"])
def get_system_metrics():
    """API Endpoint: Real-time host system resource metrics."""
    system_service = current_app.extensions["system_service"]
    return jsonify(system_service.get_system_metrics())
