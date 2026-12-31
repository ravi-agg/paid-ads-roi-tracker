import tempfile
import unittest
from pathlib import Path

from analyzer import analyze_csv, compute_campaign_metrics, render_html_report


class TestAnalyzer(unittest.TestCase):
    def test_compute_campaign_metrics_standard(self) -> None:
        row = {
            "campaign_name": "Search_Test",
            "channel": "Google Ads",
            "impressions": "10000",
            "clicks": "500",
            "leads": "50",
            "conversions": "10",
            "ad_spend": "2000",
            "revenue": "8000",
        }
        m = compute_campaign_metrics(row)
        self.assertEqual(m.ctr_pct, 5.0)
        self.assertEqual(m.cpc, 4.0)
        self.assertEqual(m.cpl, 40.0)
        self.assertEqual(m.lead_to_conv_pct, 20.0)
        self.assertEqual(m.cac, 200.0)
        self.assertEqual(m.roas, 4.0)
        self.assertEqual(m.roi_pct, 300.0)

    def test_zero_denominator_safety(self) -> None:
        row = {
            "campaign_name": "Zero_Test",
            "channel": "Facebook Ads",
            "impressions": "0",
            "clicks": "0",
            "leads": "0",
            "conversions": "0",
            "ad_spend": "0",
            "revenue": "0",
        }
        m = compute_campaign_metrics(row)
        self.assertEqual(m.ctr_pct, 0.0)
        self.assertEqual(m.roas, 0.0)
        self.assertEqual(m.roi_pct, 0.0)

    def test_analyze_sample_csv_and_html(self) -> None:
        sample = Path(__file__).parent / "sample_campaigns.csv"
        report = analyze_csv(sample)
        self.assertEqual(report["summary"]["total_campaigns"], 4)
        self.assertGreater(report["summary"]["overall_roas"], 3.0)

        with tempfile.TemporaryDirectory() as tmp:
            out_html = Path(tmp) / "report.html"
            render_html_report(report, out_html)
            content = out_html.read_text(encoding="utf-8")
            self.assertIn("Paid Ads ROI", content)
            self.assertIn("Healthcare_Search_Brand", content)


if __name__ == "__main__":
    unittest.main()
