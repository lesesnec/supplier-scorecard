"""Build scorecard.html: a supplier scorecard that is fair to small samples and to cause.

Usage: python build_scorecard.py [--data DIR] [--out scorecard.html]
"""
import argparse
import csv
import html
import math
import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
Z90 = 1.645
MIN_RECEIPTS = 10
ESCAPE_ALERT = 0.5


def wilson(k, n, z=Z90):
    """Wilson score interval for k successes in n trials."""
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def load(data_dir):
    con = sqlite3.connect(":memory:")
    for t in ("receipts", "ncrs"):
        with open(Path(data_dir) / f"{t}.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        cols = list(rows[0])
        con.execute(f"CREATE TABLE {t} ({','.join(cols)})")
        con.executemany(f"INSERT INTO {t} VALUES ({','.join('?' * len(cols))})", [tuple(r[c] for c in cols) for r in rows])
    return con


def queries(con):
    text = (HERE / "scorecard.sql").read_text()
    parts = re.split(r"^-- name: (\w+)\s*$", text, flags=re.M)
    out = {}
    for name, sql in zip(parts[1::2], parts[2::2]):
        cur = con.execute(sql)
        cols = [c[0] for c in cur.description]
        out[name] = [dict(zip(cols, r)) for r in cur.fetchall()]
    return out


def score(rows):
    total_bad = sum(r["bad_receipts"] for r in rows)
    total = sum(r["receipts"] for r in rows)
    fleet = total_bad / total
    for r in rows:
        r["defect_rate"] = r["bad_receipts"] / r["receipts"]
        r["lo"], r["hi"] = wilson(r["bad_receipts"], r["receipts"])
        r["escape_rate"] = r["escapes"] / r["ncrs_supplier"] if r["ncrs_supplier"] else 0.0
        worse = r["lo"] > fleet
        escapes = r["ncrs_supplier"] >= 3 and r["escape_rate"] >= ESCAPE_ALERT
        if r["receipts"] < MIN_RECEIPTS:
            r["call"] = "Watch: too little data"
        elif worse and escapes:
            r["call"] = "Act: corrective action + tighten inspection"
        elif worse:
            r["call"] = "Act: supplier corrective action"
        elif escapes:
            r["call"] = "Act: tighten incoming inspection"
        else:
            r["call"] = "OK"
    raw = sorted(rows, key=lambda r: -r["raw_ncrs_per_receipt"])
    for i, r in enumerate(raw, 1):
        r["raw_rank"] = i
    return fleet


def interval_chart(rows, fleet, width=1060):
    label_w, pad_r, row_h = 150, 40, 34
    plot_w = width - label_w - pad_r
    xmax = max(r["hi"] for r in rows)
    xmax = math.ceil(xmax * 10) / 10 or 1
    x = lambda v: label_w + plot_w * v / xmax
    h = len(rows) * row_h + 34
    o = [f'<svg class="chart" viewBox="0 0 {width} {h}" width="100%" role="img" aria-label="Supplier-caused defect rate with 90% interval">']
    for t in range(0, int(xmax * 10) + 1):
        v = t / 10
        o.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="4" y2="{h - 24}" class="grid"/>'
                 f'<text x="{x(v):.1f}" y="{h - 8}" text-anchor="middle" class="tick">{v:.0%}</text>')
    o.append(f'<line x1="{x(fleet):.1f}" x2="{x(fleet):.1f}" y1="0" y2="{h - 24}" class="ref"/>'
             f'<text x="{x(fleet) + 4:.1f}" y="12" class="tick">all suppliers {fleet:.0%}</text>')
    for i, r in enumerate(rows):
        y = 26 + i * row_h
        tip = (f'{r["supplier"]}: {r["bad_receipts"]} of {r["receipts"]} receipts with a supplier-caused defect '
               f'({r["defect_rate"]:.0%}; 90% interval {r["lo"]:.0%} to {r["hi"]:.0%})')
        o.append(f'<g class="mark"><title>{html.escape(tip)}</title>'
                 f'<rect x="0" y="{y - row_h / 2}" width="{width}" height="{row_h}" fill="transparent"/>'
                 f'<text x="{label_w - 12}" y="{y + 4}" text-anchor="end" class="lbl">{html.escape(r["supplier"])}</text>'
                 f'<line x1="{x(r["lo"]):.1f}" x2="{x(r["hi"]):.1f}" y1="{y}" y2="{y}" class="ci"/>'
                 f'<circle cx="{x(r["defect_rate"]):.1f}" cy="{y}" r="5" class="dot"/></g>')
    o.append("</svg>")
    return "".join(o)


CSS = """
.viz-root{color-scheme:light;--surface-1:#fff;--surface-2:#f5f5f4;--text-primary:#191919;--text-secondary:#666;--border:#e2e2e0;
--series-1:#257de0;--warn:#b54708;--warn-bg:#fff4e5;--ok:#027a48;--ok-bg:#ecfdf3;--crit:#b42318;--crit-bg:#fef3f2}
@media (prefers-color-scheme:dark){.viz-root{color-scheme:dark;--surface-1:#191919;--surface-2:#222;--text-primary:#efefef;
--text-secondary:#9c9c9c;--border:#333;--series-1:#338ced;--warn:#f5a35c;--warn-bg:#3a2612;--ok:#4ed39a;--ok-bg:#10301f;--crit:#f97066;--crit-bg:#3b1715}}
body{margin:0}.viz-root{background:var(--surface-2);color:var(--text-primary);font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;min-height:100vh;padding:28px}
.wrap{max-width:1120px;margin:0 auto}h1{font-size:22px;margin:0 0 4px}h2{font-size:15px;margin:0 0 2px}.muted,.q{color:var(--text-secondary)}.q{font-size:13px;margin:0 0 10px}
.banner{background:var(--warn-bg);color:var(--warn);border-radius:8px;padding:8px 12px;margin:12px 0 20px;font-size:13px}
.card{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:14px 16px;margin-bottom:16px}
.chart .lbl{fill:var(--text-primary);font-size:12px}.chart .tick{fill:var(--text-secondary);font-size:11px}.chart .grid{stroke:var(--border)}
.chart .ref{stroke:var(--text-secondary);stroke-dasharray:4 3}.chart .ci{stroke:var(--series-1);stroke-width:2;stroke-linecap:round}
.chart .dot{fill:var(--series-1);stroke:var(--surface-1);stroke-width:2}.chart .mark:hover .dot{r:7}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:12.5px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--border);white-space:nowrap}
th{color:var(--text-secondary);font-weight:500}td.n{text-align:right;font-variant-numeric:tabular-nums}
.pill{font-size:11.5px;border-radius:99px;padding:2px 8px}.pill.act{background:var(--crit-bg);color:var(--crit)}.pill.watch{background:var(--warn-bg);color:var(--warn)}.pill.ok{background:var(--ok-bg);color:var(--ok)}
.finding{border-left:3px solid var(--warn);padding-left:10px;margin:8px 0}
"""


def pill(call):
    kind, icon = ("act", "▲") if call.startswith("Act") else ("watch", "◆") if call.startswith("Watch") else ("ok", "●")
    return f'<span class="pill {kind}">{icon} {html.escape(call)}</span>'


def build(data_dir, out, synthetic=True):
    q = queries(load(data_dir))
    rows = q["scorecard"]
    fleet = score(rows)
    rows_by_rate = sorted(rows, key=lambda r: -r["defect_rate"])
    raw_worst = min(rows, key=lambda r: r["raw_rank"])
    findings = []
    for r in rows:
        if r["call"].startswith("Watch") and r is raw_worst:
            findings.append(f'<b>{r["supplier"]}</b> has the worst raw NCR rate, but on only {r["receipts"]} receipts. '
                            f'The 90% interval runs from {r["lo"]:.0%} to {r["hi"]:.0%}. Get more data before acting.')
    for r in rows:
        if r["ncrs_all"] >= 5 and r["ncrs_supplier"] / r["ncrs_all"] < 0.3:
            findings.append(f'<b>{r["supplier"]}</b> has {r["ncrs_all"]} NCRs but only {r["ncrs_supplier"]} {"is" if r["ncrs_supplier"] == 1 else "are"} supplier-caused. '
                            'The rest trace to our design, handling or workmanship. A raw scorecard would blame the supplier.')
        if "inspection" in r["call"]:
            findings.append(f'<b>{r["supplier"]}</b>: {r["escapes"]} of {r["ncrs_supplier"]} supplier-caused defects passed '
                            'incoming inspection and were found later. Fix the inspection plan for this part.')
        if "corrective" in r["call"]:
            findings.append(f'<b>{r["supplier"]}</b> is worse than average even at the low end of its interval '
                            f'({r["lo"]:.0%} vs. {fleet:.0%} for all suppliers). Open a supplier corrective action request.')
    late = min(rows, key=lambda r: r["on_time_rate"])
    findings.append(f'On delivery, <b>{late["supplier"]}</b> is the weakest at {late["on_time_rate"]:.0%} on time.')

    body = "".join(
        f'<tr><td>{html.escape(r["supplier"])}</td><td class="n">{r["receipts"]}</td><td class="n">{r["on_time_rate"]:.0%}</td>'
        f'<td class="n">{r["ncrs_all"]}</td><td class="n">{r["raw_rank"]}</td><td class="n">{r["ncrs_supplier"]}</td>'
        f'<td class="n">{r["defect_rate"]:.0%} ({r["lo"]:.0%} to {r["hi"]:.0%})</td>'
        f'<td class="n">{r["escapes"]} of {r["ncrs_supplier"]}</td><td>{pill(r["call"])}</td></tr>' for r in rows_by_rate)
    banner = ('<div class="banner">▲ Synthetic data. Suppliers and numbers are made up to demonstrate the method.</div>'
              if synthetic else "")
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Supplier scorecard</title><style>{CSS}</style></head><body><div class="viz-root"><div class="wrap">
<h1>Supplier scorecard</h1><div class="muted">Supplier-caused defects only, with 90% intervals · see <a href="brief.md">brief</a></div>
{banner}
<div class="card"><h2>What a buyer should take away</h2>{''.join(f'<div class="finding">{f}</div>' for f in findings)}</div>
<div class="card"><h2>Share of receipts with a supplier-caused defect</h2>
<p class="q">Dot = observed rate. Line = 90% interval: the range the true rate plausibly sits in, given how many receipts we have. Dashed line = all suppliers.</p>
{interval_chart(rows_by_rate, fleet)}</div>
<div class="card"><h2>Scorecard</h2><p class="q">"Raw rank" is what a simple NCRs-per-receipt score would say (1 = worst).</p>
<div class="tw"><table><thead><tr><th>Supplier</th><th>Receipts</th><th>On time</th><th>All NCRs</th><th>Raw rank</th>
<th>Supplier-caused NCRs</th><th>Defect rate (90% interval)</th><th>Escapes past incoming</th><th>Call</th></tr></thead>
<tbody>{body}</tbody></table></div></div>
</div></div></body></html>"""
    Path(out).write_text(page)
    return rows, fleet


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=HERE / "data")
    ap.add_argument("--out", default=HERE / "scorecard.html")
    a = ap.parse_args()
    rows, fleet = build(a.data, a.out, Path(a.data).resolve() == (HERE / "data").resolve())
    for r in rows:
        print(f'{r["supplier"]:11s} raw rank {r["raw_rank"]}  {r["call"]}')
