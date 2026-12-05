# CloudOptima v2.0 — AWS EC2 FinOps Simulator

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://cloudoptima-xhw2t7myet7wjvxyc873he.streamlit.app/)

A Python/Streamlit educational simulator for EC2 capacity planning, cost analysis and ML. No AWS account, credentials, API calls or provisioned resources.

## Features
- Eight simulated instances, 336 hourly observations each; CSV upload and export.
- CPU/RAM p95 right-sizing using vCPU and GiB demand, target utilization and a conservative T3 average CPU baseline check. Cross-family performance is not guaranteed; review before migration.
- Random Forest CPU forecast using calendar features, chronological 80/20 holdout and mean baseline; refit on full history for future forecast.
- Isolation Forest flags unusual CPU, memory, disk and network observations; not validated incident detection.
- EC2 catalogue, instance comparison, regional pricing scenarios, what-if hours and utilization, gross savings and added capacity costs.

## Pricing and data provenance
T3 reference rates and specifications: [AWS T3](https://aws.amazon.com/ec2/instance-types/t3/), consulted 2026-12-05, Linux/Unix N. Virginia. M5/C5/R5 specifications use standard instance configurations; their rates are illustrative, not independently verified. Mumbai and Ireland multipliers (1.20 and 1.15) are hypothetical, not actual AWS prices. [Regional availability](https://docs.aws.amazon.com/ec2/latest/instancetypes/ec2-instance-regions.html). No live CloudWatch data; all demo metrics are synthetic percentages. Memory would require an agent in actual EC2 monitoring. Estimates exclude credits, storage, transfer, taxes, discounts and migration. Not production sizing advice.

## Run
`pip install -r requirements.txt` then `streamlit run app.py`. Tests: `python -m pytest -q`.

## Architecture
CSV/demo → validation → rule-based optimization / Random Forest / Isolation Forest → Streamlit dashboard and CSV report. `aws_catalog.py` contains static specifications and pricing assumptions.

CSV columns: timestamp, instance, type, cpu, memory, disk, network. Use supported EC2 types and percentages 0–100. Forecast requires consecutive hourly observations. Old generic instance names are no longer supported; download the new sample.
