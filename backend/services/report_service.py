import json
import csv
import io
from typing import Dict, Any, List
from datetime import datetime, timezone
from backend.services.alert_service import AlertService
from backend.utils.logger import get_logger

logger = get_logger("ReportService")

class ReportService:
    """Service to generate exportable SOC threat intelligence reports in HTML, JSON, and CSV."""

    def __init__(self, alert_service: AlertService):
        self.alert_service = alert_service

    def generate_json_report(self, limit: int = 100) -> str:
        """Generates a structured JSON security report."""
        alerts = [a.to_dict() for a in self.alert_service.get_raw_alerts(limit=limit)]
        analytics = self.alert_service.get_analytics()

        report_data = {
            "report_title": "SentinelNIDS SOC Executive Threat Report",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "summary": {
                "total_threats_analyzed": analytics["total_alerts"],
                "severity_distribution": analytics["severity_distribution"],
                "top_attacker_ips": analytics["top_attackers"],
                "top_victim_ips": analytics["top_victims"]
            },
            "alerts": alerts
        }
        return json.dumps(report_data, indent=2)

    def generate_csv_report(self, limit: int = 100) -> str:
        """Generates a CSV formatted report string."""
        alerts = [a.to_dict() for a in self.alert_service.get_raw_alerts(limit=limit)]

        output = io.StringIO()
        writer = csv.writer(output)

        # Write CSV Header
        writer.writerow([
            "Timestamp", "Flow ID", "Severity", "Category", "Signature",
            "Protocol", "Source IP", "Source Port", "Destination IP",
            "Destination Port", "MITRE Technique ID", "MITRE Tactic"
        ])

        for a in alerts:
            mitre = a.get("mitre", {})
            writer.writerow([
                a.get("timestamp"),
                a.get("flow_id"),
                a.get("severity"),
                a.get("category"),
                a.get("signature"),
                a.get("proto"),
                a.get("src_ip"),
                a.get("src_port"),
                a.get("dest_ip"),
                a.get("dest_port"),
                mitre.get("technique_id"),
                mitre.get("tactic")
            ])

        return output.getvalue()

    def generate_html_report(self, limit: int = 100) -> str:
        """Generates a printable HTML threat intelligence summary report."""
        alerts = [a.to_dict() for a in self.alert_service.get_raw_alerts(limit=limit)]
        analytics = self.alert_service.get_analytics()
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        rows_html = ""
        for a in alerts[:50]:
            sev_class = "danger" if a["severity"] == 1 else ("warning" if a["severity"] == 2 else "info")
            rows_html += f"""
            <tr>
                <td>{a['timestamp']}</td>
                <td><span class="badge bg-{sev_class}">Sev {a['severity']}</span></td>
                <td><strong>{a['signature']}</strong></td>
                <td><code>{a['src_ip']}:{a['src_port']}</code></td>
                <td><code>{a['dest_ip']}:{a['dest_port']}</code></td>
                <td><span class="badge bg-secondary">{a['proto']}</span></td>
                <td><code>{a['mitre']['technique_id']}</code></td>
            </tr>
            """

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>SentinelNIDS Security Threat Report</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {{ background-color: #0f172a; color: #f8fafc; font-family: 'Inter', sans-serif; padding: 2rem; }}
        .card {{ background-color: #1e293b; border: 1px solid #334155; color: #f8fafc; margin-bottom: 1.5rem; }}
        table {{ color: #f8fafc; }}
        @media print {{
            body {{ background-color: #fff; color: #000; }}
            .card {{ background-color: #fff; color: #000; border: 1px solid #ccc; }}
            table {{ color: #000; }}
        }}
    </style>
</head>
<body>
    <div class="container-fluid">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <div>
                <h1 class="text-primary fw-bold">🛡️ SentinelNIDS Security Threat Report</h1>
                <p class="text-secondary">Generated on: {now_str}</p>
            </div>
            <button onclick="window.print()" class="btn btn-outline-primary d-print-none">Print / Save as PDF</button>
        </div>

        <div class="row mb-4">
            <div class="col-md-3">
                <div class="card p-3 text-center">
                    <h5>Total Threats</h5>
                    <h2 class="text-primary fw-bold">{analytics['total_alerts']}</h2>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card p-3 text-center">
                    <h5>High Severity (Sev 1)</h5>
                    <h2 class="text-danger fw-bold">{analytics['severity_distribution'].get(1, 0)}</h2>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card p-3 text-center">
                    <h5>Medium Severity (Sev 2)</h5>
                    <h2 class="text-warning fw-bold">{analytics['severity_distribution'].get(2, 0)}</h2>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card p-3 text-center">
                    <h5>Low Severity (Sev 3)</h5>
                    <h2 class="text-info fw-bold">{analytics['severity_distribution'].get(3, 0)}</h2>
                </div>
            </div>
        </div>

        <div class="card p-4">
            <h4 class="mb-3 text-primary">Detected Intrusion Alerts Summary</h4>
            <div class="table-responsive">
                <table class="table table-dark table-hover">
                    <thead>
                        <tr>
                            <th>Timestamp</th>
                            <th>Severity</th>
                            <th>Signature</th>
                            <th>Source</th>
                            <th>Destination</th>
                            <th>Protocol</th>
                            <th>MITRE ID</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</body>
</html>
"""
    def generate_pdf_report(self, limit: int = 100) -> bytes:
        """Generates a binary PDF threat report using ReportLab or fallback."""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors

            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
            styles = getSampleStyleSheet()
            story = []

            title_style = ParagraphStyle(
                'TitleStyle',
                parent=styles['Heading1'],
                fontSize=18,
                textColor=colors.HexColor('#0284c7'),
                spaceAfter=12
            )
            story.append(Paragraph("<b>SentinelNIDS Executive Security Threat Report</b>", title_style))
            story.append(Spacer(1, 10))

            analytics = self.alert_service.get_analytics()
            summary_text = (
                f"Generated on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}<br/>"
                f"<b>Total Threats Analyzed:</b> {analytics['total_alerts']} | "
                f"<b>Sev 1 (High):</b> {analytics['severity_distribution'].get(1, 0)} | "
                f"<b>Sev 2 (Med):</b> {analytics['severity_distribution'].get(2, 0)} | "
                f"<b>Sev 3 (Low):</b> {analytics['severity_distribution'].get(3, 0)}"
            )
            story.append(Paragraph(summary_text, styles['Normal']))
            story.append(Spacer(1, 15))

            alerts = [a.to_dict() for a in self.alert_service.get_raw_alerts(limit=limit)]
            table_data = [["Timestamp", "Sev", "Signature", "Source", "Destination", "Proto", "MITRE ID"]]

            for a in alerts[:40]:
                table_data.append([
                    str(a.get("timestamp"))[:19],
                    f"Sev {a.get('severity')}",
                    str(a.get("signature"))[:30],
                    f"{a.get('src_ip')}:{a.get('src_port')}",
                    f"{a.get('dest_ip')}:{a.get('dest_port')}",
                    str(a.get("proto")),
                    str(a.get("mitre", {}).get("technique_id", "T1046"))
                ])

            t = Table(table_data)
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e293b")),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,-1), 8),
                ('BOTTOMPADDING', (0,0), (-1,0), 6),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
            ]))
            story.append(t)
            doc.build(story)
            return buffer.getvalue()
        except ImportError:
            logger.warning("ReportLab library not available. Falling back to HTML format.")
            return self.generate_html_report(limit=limit).encode("utf-8")
