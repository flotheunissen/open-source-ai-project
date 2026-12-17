"""Render a repository health report as a standalone HTML document."""
from __future__ import annotations

from html import escape

from .analyzer import Report


def render_html(report: Report) -> str:
    """Render the same checks and score as the CLI's other formats."""
    rows = []
    recommendations = []
    for finding in report.findings:
        result = "PASS" if finding.status == "pass" else "TODO"
        title = escape(finding.title)
        rows.append(
            f'<tr><th scope="row">{title}</th><td>{result}</td>'
            f'<td>{finding.points}/{finding.max_points}</td>'
            f'<td>{escape(finding.detail)}</td></tr>'
        )
        if finding.recommendation:
            recommendations.append(f"<li><strong>{title}</strong> {escape(finding.recommendation)}</li>")
    next_steps = ""
    if recommendations:
        next_steps = "<h2>Recommended next steps</h2><ul>" + "".join(recommendations) + "</ul>"

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RepoPilot repository health report</title>
<style>
body {{ font: 1rem/1.5 system-ui, sans-serif; padding: 1rem; margin: auto; max-width: 64rem; }}
table {{ border-collapse: collapse; width: 100%; text-align: left; }}
th, td {{ border-bottom: 1px solid #b6c0c9; padding: .45rem; }}
code {{ overflow-wrap: anywhere; }}
</style>
</head>
<body><main>
<h1>RepoPilot repository health report</h1>
<p>Repository <code>{escape(report.path)}</code></p>
<p>Health score <strong>{report.score}/100</strong> (Grade {escape(report.grade)})</p>
<table><thead><tr><th scope="col">Check</th><th scope="col">Result</th>
<th scope="col">Score</th><th scope="col">Details</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table>
{next_steps}
<p>Generated locally by RepoPilot. No repository files were uploaded.</p>
</main></body>
</html>"""
