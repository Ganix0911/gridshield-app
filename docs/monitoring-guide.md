# GridShield - Monitoring Guide

## Overview

GridShield uses **Prometheus** for metrics collection and **Grafana** for visualization.

## Architecture

```
Flask Backend → /metrics endpoint → Prometheus (scrapes every 15s) → Grafana (dashboards)
```

## Metrics Collected

| Metric | Type | Description |
|--------|------|-------------|
| `gridshield_request_total` | Counter | Total HTTP requests by method, endpoint, status |
| `gridshield_request_latency_seconds` | Histogram | Request latency in seconds |
| `gridshield_errors_total` | Counter | Application errors by type |
| `gridshield_telemetry_events_total` | Counter | Total telemetry events generated |

## Setting Up Prometheus

### Option 1: Docker

```bash
docker run -d \
  --name prometheus \
  -p 9090:9090 \
  -v $(pwd)/monitoring/prometheus.yml:/etc/prometheus/prometheus.yml \
  --network gridshield-net \
  prom/prometheus:latest
```

### Option 2: Kubernetes

```bash
# Using Helm
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install prometheus prometheus-community/prometheus
```

### Verify Prometheus

1. Open http://localhost:9090
2. Go to **Status → Targets**
3. Confirm `gridshield-backend` target is UP

### Example Queries

```promql
# Total requests in last 5 minutes
increase(gridshield_request_total[5m])

# Request rate per second
rate(gridshield_request_total[1m])

# 95th percentile latency
histogram_quantile(0.95, rate(gridshield_request_latency_seconds_bucket[5m]))

# Error rate
rate(gridshield_errors_total[5m])

# Telemetry events per minute
rate(gridshield_telemetry_events_total[1m]) * 60
```

## Setting Up Grafana

### Option 1: Docker

```bash
docker run -d \
  --name grafana \
  -p 3001:3000 \
  -v $(pwd)/monitoring/grafana-datasource.yml:/etc/grafana/provisioning/datasources/datasource.yml \
  --network gridshield-net \
  grafana/grafana:latest
```

### Default Credentials

- Username: `admin`
- Password: `admin` (change on first login)

### Import Dashboard

1. Open http://localhost:3001
2. Go to **Dashboards → Import**
3. Upload `monitoring/grafana-dashboard.json`
4. Select **Prometheus** as the data source
5. Click **Import**

## Dashboard Panels

| Panel | Description |
|-------|-------------|
| Active Substations | Count of monitored substations |
| Failed Substations | Count of failed/critical substations |
| Telemetry Events/min | Rate of telemetry data generation |
| API Response Time | P50 and P95 request latency |
| CPU Usage | Backend process CPU utilization |
| Memory Usage | Backend process memory consumption |

## Alerting (Optional)

In Grafana, you can set up alerts:

1. Edit a panel → **Alert** tab
2. Set condition (e.g., error rate > 5/min)
3. Configure notification channel (email, Slack, etc.)
