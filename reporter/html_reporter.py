import os
from datetime import datetime


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>API Test Report</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f6f9; color: #222; padding: 30px; }}
    h1 {{ font-size: 28px; margin-bottom: 6px; color: #1a1a2e; }}
    .meta {{ color: #666; font-size: 14px; margin-bottom: 24px; }}
    .summary {{ display: flex; gap: 16px; margin-bottom: 28px; }}
    .card {{ background: #fff; border-radius: 10px; padding: 18px 28px; box-shadow: 0 2px 8px rgba(0,0,0,.07); text-align: center; }}
    .card .num {{ font-size: 36px; font-weight: 700; }}
    .card .label {{ font-size: 13px; color: #888; margin-top: 4px; }}
    .pass  .num {{ color: #22c55e; }}
    .fail  .num {{ color: #ef4444; }}
    .total .num {{ color: #3b82f6; }}
    table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 10px;
             overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,.07); }}
    th {{ background: #1a1a2e; color: #fff; padding: 12px 16px; text-align: left; font-size: 13px; }}
    td {{ padding: 11px 16px; font-size: 13px; border-bottom: 1px solid #f0f0f0; vertical-align: top; }}
    tr:last-child td {{ border-bottom: none; }}
    tr:hover td {{ background: #f8faff; }}
    .badge {{ display: inline-block; padding: 3px 10px; border-radius: 20px;
              font-size: 12px; font-weight: 600; }}
    .badge-pass {{ background: #dcfce7; color: #16a34a; }}
    .badge-fail {{ background: #fee2e2; color: #dc2626; }}
    .error {{ color: #dc2626; font-size: 12px; margin-top: 4px; white-space: pre-wrap; }}
  </style>
</head>
<body>
  <h1>API Test Report</h1>
  <p class="meta">Generated: {timestamp} &nbsp;|&nbsp; Config: {config_file}</p>

  <div class="summary">
    <div class="card total"><div class="num">{total}</div><div class="label">Total</div></div>
    <div class="card pass"> <div class="num">{passed}</div><div class="label">Passed</div></div>
    <div class="card fail"> <div class="num">{failed}</div><div class="label">Failed</div></div>
  </div>

  <table>
    <thead>
      <tr>
        <th>#</th><th>Test Name</th><th>Method</th><th>Endpoint</th>
        <th>Status</th><th>Response Time</th><th>Result</th>
      </tr>
    </thead>
    <tbody>
      {rows}
    </tbody>
  </table>
</body>
</html>"""

ROW = """
<tr>
  <td>{idx}</td>
  <td>{name}</td>
  <td><code>{method}</code></td>
  <td><code>{endpoint}</code></td>
  <td>{status_code}</td>
  <td>{response_time_ms} ms</td>
  <td>
    <span class="badge badge-{badge}">{result}</span>
    {error_html}
  </td>
</tr>"""


def generate(results: list[dict], config_file: str, output_path: str = "report.html") -> str:
    passed = sum(1 for r in results if r["passed"])
    failed = len(results) - passed

    rows = ""
    for i, r in enumerate(results, 1):
        badge = "pass" if r["passed"] else "fail"
        error_html = ""
        if not r["passed"] and r.get("error"):
            error_html = f'<div class="error">{r["error"]}</div>'
        rows += ROW.format(
            idx=i,
            name=r["name"],
            method=r.get("method", "GET"),
            endpoint=r["endpoint"],
            status_code=r.get("status_code", "—"),
            response_time_ms=r.get("response_time_ms", "—"),
            badge=badge,
            result="PASS" if r["passed"] else "FAIL",
            error_html=error_html,
        )

    html = TEMPLATE.format(
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        config_file=os.path.basename(config_file),
        total=len(results),
        passed=passed,
        failed=failed,
        rows=rows,
    )

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    return output_path
