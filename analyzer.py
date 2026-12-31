"""Paid Ads ROI & Funnel Analytics Tracker.

Computes CTR, CPC, CPL, Conversion Rate, CAC, ROAS, and ROI (%) from
Google Ads and Meta Ads CSV campaign exports.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class CampaignMetrics:
    campaign_name: str
    channel: str
    impressions: int
    clicks: int
    leads: int
    conversions: int
    ad_spend: float
    revenue: float
    ctr_pct: float
    cpc: float
    cpl: float
    lead_to_conv_pct: float
    cac: float
    roas: float
    roi_pct: float


def _safe_div(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator > 0 else 0.0


def compute_campaign_metrics(row: dict[str, str]) -> CampaignMetrics:
    """Compute marketing and financial KPIs for a single campaign row."""
    impressions = int(row["impressions"])
    clicks = int(row["clicks"])
    leads = int(row["leads"])
    conversions = int(row["conversions"])
    ad_spend = float(row["ad_spend"])
    revenue = float(row["revenue"])

    ctr_pct = round(_safe_div(clicks * 100.0, impressions), 2)
    cpc = round(_safe_div(ad_spend, clicks), 2)
    cpl = round(_safe_div(ad_spend, leads), 2)
    lead_to_conv_pct = round(_safe_div(conversions * 100.0, leads), 2)
    cac = round(_safe_div(ad_spend, conversions), 2)
    roas = round(_safe_div(revenue, ad_spend), 2)
    roi_pct = round(_safe_div((revenue - ad_spend) * 100.0, ad_spend), 2)

    return CampaignMetrics(
        campaign_name=row["campaign_name"].strip(),
        channel=row["channel"].strip(),
        impressions=impressions,
        clicks=clicks,
        leads=leads,
        conversions=conversions,
        ad_spend=round(ad_spend, 2),
        revenue=round(revenue, 2),
        ctr_pct=ctr_pct,
        cpc=cpc,
        cpl=cpl,
        lead_to_conv_pct=lead_to_conv_pct,
        cac=cac,
        roas=roas,
        roi_pct=roi_pct,
    )


def analyze_csv(csv_path: Path) -> dict:
    """Load campaign CSV and return per-campaign and overall summary metrics."""
    campaigns: list[CampaignMetrics] = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            campaigns.append(compute_campaign_metrics(row))

    total_spend = sum(c.ad_spend for c in campaigns)
    total_revenue = sum(c.revenue for c in campaigns)
    total_clicks = sum(c.clicks for c in campaigns)
    total_impressions = sum(c.impressions for c in campaigns)
    total_leads = sum(c.leads for c in campaigns)
    total_conversions = sum(c.conversions for c in campaigns)

    summary = {
        "total_campaigns": len(campaigns),
        "total_spend": round(total_spend, 2),
        "total_revenue": round(total_revenue, 2),
        "overall_ctr_pct": round(_safe_div(total_clicks * 100.0, total_impressions), 2),
        "overall_cpl": round(_safe_div(total_spend, total_leads), 2),
        "overall_cac": round(_safe_div(total_spend, total_conversions), 2),
        "overall_roas": round(_safe_div(total_revenue, total_spend), 2),
        "overall_roi_pct": round(_safe_div((total_revenue - total_spend) * 100.0, total_spend), 2),
    }
    return {"summary": summary, "campaigns": [asdict(c) for c in campaigns]}


def render_html_report(report: dict, output_path: Path) -> None:
    """Render a standalone HTML dashboard from analyzed campaign metrics."""
    s = report["summary"]
    rows_html = "\n".join(
        f"<tr><td>{html.escape(c['campaign_name'])}</td>"
        f"<td>{html.escape(c['channel'])}</td>"
        f"<td>{c['ad_spend']:.2f}</td>"
        f"<td>{c['ctr_pct']:.2f}%</td>"
        f"<td>{c['cpl']:.2f}</td>"
        f"<td>{c['roas']:.2f}x</td>"
        f"<td>{c['roi_pct']:.1f}%</td></tr>"
        for c in report["campaigns"]
    )
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Paid Ads ROI Report</title>
<style>
  body {{ font-family: -apple-system, sans-serif; margin: 32px; color: #111827; }}
  h1 {{ margin-bottom: 12px; }}
  .kpis {{ display: flex; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }}
  .card {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 14px 18px; min-width: 140px; }}
  .label {{ font-size: 12px; color: #475569; text-transform: uppercase; }}
  .val {{ font-size: 20px; font-weight: 700; margin-top: 4px; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ border: 1px solid #e2e8f0; padding: 8px 10px; text-align: left; font-size: 14px; }}
  th {{ background: #0f172a; color: #ffffff; }}
</style>
</head>
<body>
  <h1>Paid Ads ROI &amp; Funnel Report</h1>
  <div class="kpis">
    <div class="card"><div class="label">Total Spend</div><div class="val">{s['total_spend']:.2f}</div></div>
    <div class="card"><div class="label">Total Revenue</div><div class="val">{s['total_revenue']:.2f}</div></div>
    <div class="card"><div class="label">Overall ROAS</div><div class="val">{s['overall_roas']:.2f}x</div></div>
    <div class="card"><div class="label">Overall ROI</div><div class="val">{s['overall_roi_pct']:.1f}%</div></div>
    <div class="card"><div class="label">Avg CPL</div><div class="val">{s['overall_cpl']:.2f}</div></div>
  </div>
  <table>
    <thead>
      <tr><th>Campaign</th><th>Channel</th><th>Spend</th><th>CTR</th><th>CPL</th><th>ROAS</th><th>ROI</th></tr>
    </thead>
    <tbody>
      {rows_html}
    </tbody>
  </table>
</body>
</html>"""
    output_path.write_text(doc, encoding="utf-8")


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze Paid Ads CSV campaign ROI.")
    parser.add_argument("csv_file", type=Path, help="Path to campaign CSV file")
    parser.add_argument("--html", type=Path, default=None, help="Optional HTML output path")
    args = parser.parse_args(list(argv) if argv is not None else None)

    report = analyze_csv(args.csv_file)
    print(json.dumps(report, indent=2))
    if args.html is not None:
        render_html_report(report, args.html)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
