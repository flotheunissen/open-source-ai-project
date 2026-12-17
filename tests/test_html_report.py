import sys
from html import escape

import pytest

from repopilot.analyzer import Finding, Report
from repopilot.cli import main
from repopilot.html_report import render_html


def test_html_cli_writes_a_standalone_report(tmp_path, monkeypatch, capsys):
    (tmp_path / "README.md").touch()
    output = tmp_path / "report.html"
    monkeypatch.setattr(sys, "argv", ["repopilot", str(tmp_path), "--html", "-o", str(output)])
    main()
    html = output.read_text(encoding="utf-8")
    assert "15/100" in html
    assert "Project documentation" in html
    assert "Recommended next steps" in html
    assert "<script" not in html
    assert "<link" not in html
    assert "Report written" in capsys.readouterr().out


def test_html_escapes_report_text():
    text = 'example <tag> & "quoted"'
    report = Report(text, 0, text, (Finding("x", text, "needs-attention", 0, 1, text, text),))
    html = render_html(report)
    assert text not in html
    assert html.count(escape(text)) == 6


def test_formats_are_mutually_exclusive(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["repopilot", str(tmp_path), "--html", "--json"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
