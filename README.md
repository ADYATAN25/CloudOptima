# CloudOptima
Cloud resource right-sizing and ML forecasting prototype | Python · Streamlit · Scikit-learn

## Features
- Interactive CPU history and CPU/RAM p95 dashboard
- Capacity recommendations and compute-only cost estimates
- Random Forest hourly CPU forecasting with chronological holdout and mean baseline
- Isolation Forest anomaly exploration
- CSV upload and report export

## Architecture
CSV or seeded synthetic workload → validation → sizing / forecasting / anomaly analysis → Streamlit dashboard → CSV report.

## Run locally
Python 3.11 recommended.
```sh
pip install -r requirements.txt
streamlit run app.py
python -m pytest -q
```
## Browser deployment
Create a public GitHub repository named CloudOptima. Upload the extracted files at repository root (not the ZIP). Include hidden .streamlit and .github folders if possible. At https://share.streamlit.io/ sign in with GitHub, create an app from the repository, select main and app.py, choose Python 3.11 if available, and deploy. No secrets needed. Add your deployed URL to the repository About and README.

## Dataset
sample.csv contains 2,688 synthetic hourly observations across eight instances. Required columns: timestamp, instance, type, cpu, memory, disk, network. All four metrics are percentages from 0 to 100. One catalog type per instance; unique timestamps per instance. Forecasting needs at least 48 consecutive hourly observations per instance. Types: general.small, general.medium, general.large, general.xlarge. These are fictional reference configurations, not AWS SKUs.

## Methods and measured demo results
Sizing estimates demand from p95 CPU × current vCPU and p95 memory × current RAM. Choose the cheapest catalog configuration satisfying both demands at the target utilization. If none fits, flag for capacity review. Cost = hourly reference price × monthly hours. Negative savings mean additional capacity cost. Default demo current cost $438.00, projected $474.50 (upsizing costs exceed downsizing savings by $36.50). No guaranteed savings.

Random Forest uses sine/cosine hour and weekday features, chronological 80/20 split, then refits on full history. For vm-01, measured demo holdout MAE 4.352 percentage points, RMSE 6.388, R² 0.436, mean baseline MAE 6.801. These are synthetic-data results only. Isolation Forest fits the selected instance's history and flags the configured fraction approximately; no labelled anomaly accuracy is claimed.

## Limitations
No AWS account, live telemetry, live pricing, automatic scaling or actual billing integration. Forecasts are calendar-pattern estimates, not workload guarantees. Sizing ignores disk/network constraints, burst credits, migration, taxes and discounts; validate recommendations before acting. Anomaly flags are not confirmed incidents. No separate backend.
