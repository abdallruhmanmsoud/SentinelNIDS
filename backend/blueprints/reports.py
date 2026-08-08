from flask import Blueprint, render_template, Response, request, current_app
from backend.utils.decorators import login_required

reports_bp = Blueprint("reports", __name__)

@reports_bp.route("/reports")
@login_required
def reports_view():
    """Renders Report Generation dashboard."""
    return render_template("reports.html")

@reports_bp.route("/reports/export/<fmt>")
@login_required
def export_report(fmt: str):
    """Exports threat report in HTML, CSV, or JSON format."""
    report_service = current_app.extensions["report_service"]
    limit = request.args.get("limit", 100, type=int)

    if fmt == "json":
        data = report_service.generate_json_report(limit=limit)
        return Response(data, mimetype="application/json", headers={"Content-Disposition": "attachment;filename=sentinelnids_report.json"})

    elif fmt == "csv":
        data = report_service.generate_csv_report(limit=limit)
        return Response(data, mimetype="text/csv", headers={"Content-Disposition": "attachment;filename=sentinelnids_report.csv"})

    elif fmt == "pdf":
        pdf_bytes = report_service.generate_pdf_report(limit=limit)
        if isinstance(pdf_bytes, bytes) and pdf_bytes.startswith(b"%PDF"):
            return Response(pdf_bytes, mimetype="application/pdf", headers={"Content-Disposition": "inline;filename=sentinelnids_report.pdf"})
        return Response(pdf_bytes, mimetype="text/html")

    elif fmt == "html":
        data = report_service.generate_html_report(limit=limit)
        return Response(data, mimetype="text/html")

    return "Invalid format specified", 400
