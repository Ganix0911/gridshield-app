# GridShield - Logging Guide

## Overview

GridShield uses the **ELK Stack** (Elasticsearch, Logstash, Kibana) for centralized logging.

## Architecture

```
Flask Backend (JSON logs) → Logstash (parse & transform) → Elasticsearch (store & index) → Kibana (visualize)
```

## Log Format

The Flask backend outputs structured JSON logs:

```json
{
  "timestamp": "2024-01-15T10:30:00.000Z",
  "level": "INFO",
  "message": "Fetched 5 substations",
  "module": "app",
  "function": "get_substations"
}
```

## Setting Up the ELK Stack

### Start ELK Services

```bash
cd logging
docker compose -f docker-compose.elk.yml up -d
```

This starts:
- **Elasticsearch** on port `9200`
- **Logstash** on port `5044`
- **Kibana** on port `5601`

### Verify Elasticsearch

```bash
curl http://localhost:9200
# Should return cluster info with status "green" or "yellow"

curl http://localhost:9200/_cat/indices
# Should show gridshield-logs indices after logs start flowing
```

### Access Kibana

1. Open http://localhost:5601
2. Wait ~1 minute for Kibana to fully start

## Viewing Logs in Kibana

### Step 1: Create Index Pattern

1. Go to **Management → Stack Management → Index Patterns**
2. Click **Create Index Pattern**
3. Pattern: `gridshield-logs-*`
4. Time field: `@timestamp`
5. Click **Create**

### Step 2: Explore Logs

1. Go to **Discover**
2. Select the `gridshield-logs-*` index pattern
3. Set time range to "Last 15 minutes"
4. You should see log entries from the Flask backend

### Step 3: Useful Filters

| Filter | Purpose |
|--------|---------|
| `level: ERROR` | Show only error logs |
| `level: WARNING` | Show warning logs (failures, outages) |
| `function: simulate_failure` | Logs from failure simulation |
| `message: *substation*` | All substation-related logs |

## Log Types Collected

| Source | Log Type | Example |
|--------|----------|---------|
| Flask Backend | API request logs | "Fetched 5 substations" |
| Flask Backend | Error logs | "Database connection failed" |
| Flask Backend | Simulation logs | "Simulated failure at Substation Alpha" |
| Flask Backend | Telemetry logs | "Telemetry generation error" |

## Stopping ELK Stack

```bash
cd logging
docker compose -f docker-compose.elk.yml down

# Remove data volumes:
docker compose -f docker-compose.elk.yml down -v
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Elasticsearch won't start | Increase Docker memory to 4GB+ |
| No logs in Kibana | Check Logstash logs: `docker logs gridshield-logstash` |
| Index pattern not found | Wait 1-2 minutes for first logs to arrive |
| Kibana loading forever | Elasticsearch may still be starting up |
