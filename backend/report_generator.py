"""
Cyber Incident Response Report Generator
Produces a high-impact, printable HTML/PDF Security Advisory Report for SOC and Faculty.
"""

import datetime

def generate_incident_report_html(flow_data, analysis_data, model_name="DeepFlowGuardNet"):
    threat = analysis_data.get('detected_threat', 'Unknown Threat')
    confidence = analysis_data.get('confidence_score', '98.5%')
    severity = analysis_data.get('severity_level', 'HIGH')
    risk_score = analysis_data.get('risk_score', '8.5')
    mitre = analysis_data.get('mitre_framework', 'MITRE ATT&CK')
    summary = analysis_data.get('executive_summary', 'Automated anomaly detected.')
    evidence = analysis_data.get('behavioral_evidence', 'Statistical flow indicators observed.')
    impact = analysis_data.get('operational_impact', 'Potential service interruption.')
    steps = analysis_data.get('actionable_remediation', [])
    raw_analysis = analysis_data.get('raw_analysis', None)
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    
    sev_color = "#ef4444" if severity == "CRITICAL" else ("#f97316" if severity == "HIGH" else "#eab308")
    
    steps_html = ""
    for s in steps:
        if s.startswith("iptables") or s.startswith("limit_req") or s.startswith("sysctl") or s.startswith("SecRule"):
            steps_html += f"<div class='code-snippet'>{s}</div>"
        else:
            steps_html += f"<li>{s}</li>"
            
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>FlowGuard Incident Report: {threat}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: #0f172a;
            color: #e2e8f0;
            margin: 0;
            padding: 40px;
        }}
        .report-card {{
            max-width: 900px;
            margin: 0 auto;
            background-color: #1e293b;
            border-radius: 12px;
            border: 1px solid #334155;
            padding: 35px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.4);
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid #334155;
            padding-bottom: 20px;
            margin-bottom: 25px;
        }}
        .title {{
            font-size: 24px;
            font-weight: 800;
            color: #38bdf8;
            margin: 0;
        }}
        .subtitle {{
            font-size: 13px;
            color: #94a3b8;
            margin-top: 4px;
        }}
        .badge {{
            display: inline-block;
            background-color: {sev_color};
            color: white;
            font-size: 13px;
            font-weight: 700;
            padding: 6px 14px;
            border-radius: 20px;
        }}
        .grid-kpi {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
            margin-bottom: 25px;
        }}
        .kpi-box {{
            background-color: #0f172a;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 12px;
            text-align: center;
        }}
        .kpi-val {{
            font-size: 18px;
            font-weight: 700;
            color: #f8fafc;
        }}
        .kpi-lbl {{
            font-size: 12px;
            color: #94a3b8;
            margin-top: 3px;
        }}
        .section-title {{
            font-size: 16px;
            font-weight: 700;
            color: #38bdf8;
            border-left: 4px solid #38bdf8;
            padding-left: 10px;
            margin-top: 25px;
            margin-bottom: 12px;
        }}
        .content-box {{
            background-color: #0f172a;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 15px;
            font-size: 14px;
            line-height: 1.6;
            color: #cbd5e1;
        }}
        .code-snippet {{
            background-color: #020617;
            border: 1px solid #1e293b;
            color: #38bdf8;
            font-family: monospace;
            padding: 10px;
            border-radius: 6px;
            margin: 8px 0;
            font-size: 13px;
            word-break: break-all;
        }}
        .footer {{
            text-align: center;
            font-size: 12px;
            color: #64748b;
            margin-top: 35px;
            border-top: 1px solid #334155;
            padding-top: 15px;
        }}
        @media print {{
            body {{
                background-color: #ffffff;
                color: #000000;
                padding: 0;
            }}
            .report-card {{
                box-shadow: none;
                border: none;
                background-color: #ffffff;
                padding: 10px;
            }}
            .content-box, .kpi-box {{
                background-color: #f8fafc;
                border-color: #e2e8f0;
                color: #0f172a;
            }}
            .kpi-val {{ color: #0f172a; }}
        }}
    </style>
</head>
<body>
    <div class="report-card">
        <div class="header">
            <div>
                <h1 class="title">FlowGuard NDR — Incident Dossier</h1>
                <div class="subtitle">Zero-payload encrypted flow inspection and threat remediation</div>
            </div>
            <div>
                <span class="badge">{severity.capitalize()} Priority</span>
            </div>
        </div>

        <div class="grid-kpi">
            <div class="kpi-box">
                <div class="kpi-val">{threat}</div>
                <div class="kpi-lbl">Threat category</div>
            </div>
            <div class="kpi-box">
                <div class="kpi-val">{confidence}</div>
                <div class="kpi-lbl">Confidence score</div>
            </div>
            <div class="kpi-box">
                <div class="kpi-val">{risk_score} / 10</div>
                <div class="kpi-lbl">Risk score</div>
            </div>
            <div class="kpi-box">
                <div class="kpi-val">{model_name}</div>
                <div class="kpi-lbl">Detection engine</div>
            </div>
        </div>

        <div class="section-title">1. Executive Threat Summary</div>
        <div class="content-box">
            {summary}
        </div>

        <div class="section-title">2. Flow Behavioral Evidence (Zero Payload Inspection)</div>
        <div class="content-box">
            <pre style="margin: 0; font-family: inherit; white-space: pre-wrap;">{evidence}</pre>
        </div>

        <div class="section-title">3. Operational Impact & MITRE ATT&CK Mapping</div>
        <div class="content-box">
            <p><strong>Framework Mapping:</strong> <code>{mitre}</code></p>
            <p><strong>System Impact:</strong> {impact}</p>
        </div>

        <div class="section-title">4. Actionable Mitigation & Defensive Directives</div>
        <div class="content-box">
            <ul>
                {steps_html}
            </ul>
        </div>

        <div class="footer">
            Generated on {timestamp} | FlowGuard Network Detection & Response (NDR) Enterprise Console | Threat Remediation Telemetry
        </div>
    </div>
</body>
</html>
"""
    return html_content
