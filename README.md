# Paid Ads ROI & Funnel Analytics Tracker

A lightweight, zero-dependency Python toolkit for **Digital Marketers & Performance Analysts** to audit **Google Ads** and **Meta (Facebook) Ads** CSV campaign exports, compute core unit-economics KPIs (`CTR`, `CPC`, `CPL`, `Conversion Rate`, `CAC`, `ROAS`, `ROI %`), and generate a clean HTML executive dashboard.

## Features
- Parses standard campaign CSV exports (`campaign_name`, `channel`, `impressions`, `clicks`, `leads`, `conversions`, `ad_spend`, `revenue`).
- Calculates per-campaign and channel-level KPIs with safe division guards.
- Outputs a structured JSON summary and a standalone interactive HTML report.
- Includes unit tests (`unittest`) and sample anonymized healthcare lead-generation data.

## Quick Start
```bash
python3 analyzer.py sample_campaigns.csv --html report.html
```

## Run Tests
```bash
python3 -m unittest test_analyzer.py -v
```

## License
MIT
