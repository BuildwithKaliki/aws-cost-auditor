"""Report renderers: console, markdown, HTML, all zero-dependency."""

from datetime import datetime, timezone

WASTE = "🡒"


def _totals(findings):
    total = sum(f.monthly_est for f in findings)
    return total, total * 12


def render_console(findings, accounts, regions, demo=False):
    scope = ",".join(sorted(accounts))
    print(f"aws-cost-auditor · scanning {'(demo) ' if demo else ''}{scope} · regions: {', '.join(regions)}")
    print("─" * 54)
    by_check = {}
    for f in findings:
        by_check.setdefault(f.check, []).append(f)
    for check, items in sorted(by_check.items()):
        est = sum(i.monthly_est for i in items)
        est_s = f"est. ${est:,.2f}/mo" if est else "est. —"
        print(f"  {check:<22}{len(items):>4} findings   {est_s:>16}")
    print("─" * 54)
    total, annual = _totals(findings)
    if findings:
        print(f"  TOTAL identified: ${total:,.2f}/mo (~${annual:,.2f}/yr)  ·  {len(findings)} findings")
    else:
        print("  clean — no findings")


def render_markdown(findings, accounts, regions):
    total, annual = _totals(findings)
    lines = [
        "# aws-cost-auditor report",
        "",
        f"- **generated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- **accounts:** {', '.join(sorted(accounts))}",
        f"- **regions:** {', '.join(regions)}",
        f"- **identified waste:** ~${total:,.2f}/mo (~${annual:,.2f}/yr)",
        "",
    ]
    by_check = {}
    for f in findings:
        by_check.setdefault(f.check, []).append(f)
    for check, items in sorted(by_check.items()):
        lines += [f"## {check} ({len(items)})", ""]
        lines += ["| resource | region | detail | est/mo |", "|---|---|---|---|"]
        for f in sorted(items, key=lambda x: -x.monthly_est):
            est = f"${f.monthly_est:,.2f}" if f.monthly_est else "—"
            lines.append(f"| `{f.resource_id}` | {f.region} | {f.description} | {est} |")
        lines.append("")
    if not findings:
        lines += ["No findings — account is clean for the checks selected."]
    return "\n".join(lines)


_HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>aws-cost-auditor report</title>
<style>
  body{{font-family:ui-monospace,Menlo,Consolas,monospace;background:#0d1117;color:#c9d1d9;margin:0;padding:2rem}}
  h1{{color:#3fb950;font-size:1.4rem}} table{{border-collapse:collapse;width:100%;margin:1rem 0 2rem;font-size:.85rem}}
  th,td{{border:1px solid #30363d;padding:.45rem .6rem;text-align:left;vertical-align:top}}
  th{{background:#161b22;color:#58a6ff}} tr:hover td{{background:#161b22}}
  .check{{color:#d29922;margin-top:2rem;font-weight:700}}
  .total{{border:1px solid #30363d;background:#161b22;padding:1rem;border-radius:8px}}
  .money{{color:#3fb950;font-weight:700}} small{{color:#8b949e}}
</style></head><body>
<h1>aws-cost-auditor</h1>
<p><small>accounts: {accounts} · regions: {regions} · generated {ts}</small></p>
<div class="total">identified waste: <span class="money">${total}/mo</span> <small>(~${annual}/yr · {count} findings)</small></div>
{body}
<p><small>estimates are on-demand price floors, not quotes · verify before acting</small></p>
</body></html>"""


def render_html(findings, accounts, regions):
    by_check = {}
    for f in findings:
        by_check.setdefault(f.check, []).append(f)
    parts = []
    for check, items in sorted(by_check.items()):
        rows = "".join(
            f"<tr><td><code>{f.resource_id}</code></td><td>{f.region}</td>"
            f"<td>{f.description}</td><td>${f.monthly_est:,.2f}</td></tr>"
            for f in sorted(items, key=lambda x: -x.monthly_est)
        )
        parts.append(f'<div class="check">{check} ({len(items)})</div>')
        parts.append(f"<table><tr><th>resource</th><th>region</th><th>detail</th><th>est/mo</th></tr>{rows}</table>")
    total, annual = _totals(findings)
    return _HTML.format(
        accounts=", ".join(sorted(accounts)),
        regions=", ".join(regions),
        ts=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        total=f"{total:,.2f}",
        annual=f"{annual:,.2f}",
        count=len(findings),
        body="\n".join(parts),
    )
