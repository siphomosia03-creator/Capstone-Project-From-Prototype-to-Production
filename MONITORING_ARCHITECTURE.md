# Monitoring & Architecture Documentation

## 1. Architecture Overview
Our observability stack consists of three layers:
1. **Application Layer:** FastAPI serves the model. Evidently AI runs asynchronously (or via cron) to compare recent inference traffic against the baseline training data.
2. **Metrics & Visualization:** Prometheus scrapes latency and error metrics from the API. Grafana connects to Prometheus to display dashboards.
3. **Alerting:** A Python script (`alerting.py`) triggers a webhook to Slack if the Population Stability Index (PSI) or Evidently drift score exceeds 0.2.

## 2. Chosen Metrics
- **p95 Latency:** Ensures 95% of users get responses under 200ms (SLA requirement).
- **Error Rate:** Tracks HTTP 500s and 422s to detect validation or server crashes.
- **Data Drift Score:** Monitors the `amount_log` feature specifically. If transaction amounts shift significantly (e.g., during a holiday season), the model may become biased, triggering a retraining pipeline.

## 3. Threshold Rationale
- **Drift Threshold (0.2):** A drift score > 0.2 indicates that more than 20% of the features have statistically significant shifts. This is the standard threshold in Evidently AI before model performance degradation occurs.
- **Auto-scaling (70% CPU):** Setting the HPA target to 70% CPU ensures headroom for sudden traffic spikes before additional pods are provisioned, maintaining latency SLAs.

## 4. Grafana Dashboard (Mockup)
*(In a real environment, screenshots of the Grafana UI would be placed here)*
- **Panel 1:** Time series of API p95 Latency (Green < 200ms, Red > 200ms).
- **Panel 2:** Rate of 422 Unprocessable Entity errors.
- **Panel 3:** Evidently Drift Score (Gauge chart with threshold at 0.2).