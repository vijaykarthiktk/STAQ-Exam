"""Generates an ExtentReports-style HTML report (reports/extent-report.html).

ExtentReports is the Java report library; this small generator produces the
same style of report for our Python suite: a dashboard (total/pass/fail,
pass %), environment table, and one card per test with its screenshot.
Input : reports/test-results.json   (written by conftest.py during the run)
Output: reports/extent-report.html
"""
import html
import json
from datetime import datetime
from pathlib import Path

import config


def _load_results():
    if Path(config.RESULTS_FILE).exists():
        with open(config.RESULTS_FILE, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
    return []


def generate():
    results = _load_results()
    total = len(results)
    passed = sum(1 for r in results if r["status"] == "PASSED")
    failed = total - passed
    pass_pct = round(passed * 100 / total, 1) if total else 0
    now = datetime.now().strftime("%d %B %Y, %I:%M %p")

    cards = []
    for r in results:
        colour = "green" if r["status"] == "PASSED" else "red"
        # screenshot path is stored relative to the reports/ folder
        shot = r.get("screenshot", "")
        shot_html = (f'<a href="{html.escape(shot)}"><img src="{html.escape(shot)}" '
                     f'alt="screenshot" style="max-width:520px;border:1px solid #ccc"></a>') if shot else ""
        cards.append(f"""
        <div class="card">
          <h3><span style="color:{colour}">&#9679;</span> {html.escape(r['name'])}
              <span class="badge" style="background:{colour}">{r['status']}</span></h3>
          <p><b>Duration:</b> {r['duration']:.2f} s &nbsp;|&nbsp; <b>Time:</b> {html.escape(r.get('time',''))}</p>
          {('<p><b>Error:</b> ' + html.escape(r.get('error','')) + '</p>') if r.get('error') else ''}
          {shot_html}
        </div>""")

    page = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>STQA Extent Report - OrangeHRM</title>
<style>
 body{{font-family:Arial,sans-serif;background:#f4f6f9;margin:0;padding:24px;color:#222}}
 h1{{margin:0 0 4px}} .sub{{color:#666;margin-bottom:18px}}
 .row{{display:flex;gap:14px;flex-wrap:wrap;margin-bottom:18px}}
 .stat{{background:#fff;border-radius:10px;padding:16px 22px;box-shadow:0 1px 4px #0002;min-width:150px}}
 .stat b{{font-size:28px;display:block}} .stat span{{color:#666;font-size:13px}}
 .card{{background:#fff;border-radius:10px;padding:16px 20px;margin-bottom:14px;box-shadow:0 1px 4px #0002}}
 .badge{{color:#fff;font-size:12px;padding:3px 10px;border-radius:12px;vertical-align:middle}}
 table{{background:#fff;border-collapse:collapse;box-shadow:0 1px 4px #0002;margin-bottom:18px}}
 td,th{{border:1px solid #ddd;padding:8px 14px;text-align:left;font-size:14px}}
</style></head><body>
<h1>STQA Extent Report</h1><div class="sub">OrangeHRM (opensource-demo) &middot; Selenium POM &middot; {now}</div>
<div class="row">
  <div class="stat"><span>Total Tests</span><b>{total}</b></div>
  <div class="stat"><span>Passed</span><b style="color:green">{passed}</b></div>
  <div class="stat"><span>Failed</span><b style="color:red">{failed}</b></div>
  <div class="stat"><span>Pass %</span><b>{pass_pct}%</b></div>
</div>
<table><tr><th colspan="2">Environment</th></tr>
<tr><td>Application</td><td>OrangeHRM Demo</td></tr>
<tr><td>Browser</td><td>Chrome (headless via Selenium Manager)</td></tr>
<tr><td>Framework</td><td>Python + Selenium POM + Pytest</td></tr>
<tr><td>Base URL</td><td>{html.escape(config.BASE_URL)}</td></tr></table>
{''.join(cards) if cards else '<p>No results found. Run: python run_all_tests.py</p>'}
</body></html>"""

    out = Path(config.EXTENT_REPORT)
    out.write_text(page, encoding="utf-8")
    print(f"Extent report generated: {out}  (total={total}, passed={passed}, failed={failed}, pass={pass_pct}%)")
    return out


if __name__ == "__main__":
    generate()
