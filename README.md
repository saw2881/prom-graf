# Prometheus & Grafana Hands-On Learning Guide

## Prerequisites
- Docker Desktop installed and running
- Basic understanding of HTTP and REST APIs

---

## Quick Start

Open a terminal in this folder and run:

```bash
docker-compose up -d --build
```

Wait about 30 seconds, then access:
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (login: admin / admin123)
- **Sample App**: http://localhost:8000
- **Node Exporter**: http://localhost:9100/metrics

---

## Lesson 1: Understanding Prometheus

### What is Prometheus?
Prometheus is an open-source monitoring system that:
- **Scrapes** metrics from targets (your apps, servers, etc.)
- **Stores** time-series data (metrics over time)
- **Queries** data using PromQL (Prometheus Query Language)
- **Alerts** when conditions are met

### Architecture
```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Your App      │────▶│   Prometheus    │────▶│    Grafana      │
│ (exposes /metrics)    │ (scrapes & stores)    │ (visualizes)    │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

### Exercise 1.1: Explore Prometheus UI

1. Open http://localhost:9090
2. Click **Status > Targets** - see what Prometheus is monitoring
3. Click **Status > Configuration** - see the scrape configuration
4. Go back to home and try these queries in the search box:

```promql
# How many targets are UP?
up

# Show all HTTP request counts
http_requests_total

# Show active users metric
active_users
```

### Exercise 1.2: Understand Metric Types

Visit http://localhost:8000/metrics to see raw metrics. Notice:

1. **COUNTER** (always increases):
```
# HELP http_requests_total Total HTTP requests
# TYPE http_requests_total counter
http_requests_total{endpoint="/",method="GET",status="200"} 5.0
```

2. **GAUGE** (can go up/down):
```
# HELP active_users Number of currently active users
# TYPE active_users gauge
active_users 42.0
```

3. **HISTOGRAM** (distribution):
```
# HELP request_latency_seconds Request latency in seconds
# TYPE request_latency_seconds histogram
request_latency_seconds_bucket{endpoint="/",le="0.01"} 2.0
request_latency_seconds_bucket{endpoint="/",le="0.05"} 5.0
```

---

## Lesson 2: PromQL - The Query Language

### Basic Queries

Try these in Prometheus (http://localhost:9090):

```promql
# Instant vector - current value
http_requests_total

# Filter by label
http_requests_total{status="200"}

# Multiple label filters
http_requests_total{endpoint="/api/users", status="200"}

# Regex matching
http_requests_total{endpoint=~"/api/.*"}

# Not equal
http_requests_total{status!="500"}
```

### Range Vectors & Functions

```promql
# Rate of requests over last 1 minute
rate(http_requests_total[1m])

# Increase in requests over last 5 minutes
increase(http_requests_total[5m])

# Average over time
avg_over_time(active_users[5m])

# Maximum value
max(active_users)

# Sum of all requests by endpoint
sum by (endpoint) (http_requests_total)
```

### Exercise 2.1: Write Your Own Queries

1. Find the request rate for the `/api/heavy` endpoint
2. Calculate the error rate (status=500)
3. Find the 95th percentile latency

<details>
<summary>Solutions</summary>

```promql
# 1. Request rate for /api/heavy
rate(http_requests_total{endpoint="/api/heavy"}[1m])

# 2. Error rate
rate(http_requests_total{status="500"}[5m])

# 3. 95th percentile latency
histogram_quantile(0.95, rate(request_latency_seconds_bucket[5m]))
```
</details>

---

## Lesson 3: Grafana Basics

### What is Grafana?
Grafana is a visualization platform that:
- Creates beautiful dashboards
- Connects to many data sources (Prometheus, MySQL, etc.)
- Supports alerting
- Enables sharing and collaboration

### Exercise 3.1: Explore the Pre-built Dashboard

1. Open http://localhost:3000
2. Login with `admin` / `admin123`
3. Click **Dashboards** in the left menu
4. Open **Learning > Learning Dashboard**
5. Observe the panels updating in real-time

### Exercise 3.2: Create Your First Panel

1. Click **+** (New) > **New Dashboard**
2. Click **+ Add visualization**
3. Select **Prometheus** as data source
4. Enter this query: `rate(http_requests_total[1m])`
5. Change visualization type (top right) to **Time series**
6. Click **Apply**

### Exercise 3.3: Understanding Panel Types

| Panel Type | Best For | Example Metric |
|-----------|----------|----------------|
| Time Series | Trends over time | Request rate |
| Stat | Single important number | Total requests |
| Gauge | Values with thresholds | CPU usage |
| Bar Chart | Comparisons | Requests by endpoint |
| Table | Detailed data | Top 10 errors |
| Heatmap | Distribution patterns | Latency distribution |

---

## Lesson 4: Generate Traffic & Watch Metrics

### Exercise 4.1: Load Testing

Open a new terminal and run:

```bash
# Generate some traffic (100 requests to each endpoint)
for i in {1..100}; do curl -s http://localhost:8000/ > /dev/null; done
for i in {1..50}; do curl -s http://localhost:8000/api/users > /dev/null; done
for i in {1..30}; do curl -s http://localhost:8000/api/heavy > /dev/null; done
for i in {1..20}; do curl -s http://localhost:8000/api/error > /dev/null; done
```

**Windows PowerShell alternative:**
```powershell
1..100 | ForEach-Object { Invoke-WebRequest -Uri http://localhost:8000/ -UseBasicParsing | Out-Null }
1..50 | ForEach-Object { Invoke-WebRequest -Uri http://localhost:8000/api/users -UseBasicParsing | Out-Null }
1..30 | ForEach-Object { Invoke-WebRequest -Uri http://localhost:8000/api/heavy -UseBasicParsing | Out-Null }
1..20 | ForEach-Object { Invoke-WebRequest -Uri http://localhost:8000/api/error -UseBasicParsing | Out-Null }
```

Now watch:
1. Prometheus: See counters increase
2. Grafana: Watch graphs spike

---

## Lesson 5: Alerts

### Understanding Alerts

Check `prometheus/alert_rules.yml` to see alert definitions.

### Exercise 5.1: View Alerts in Prometheus

1. Open http://localhost:9090/alerts
2. See the alert rules we defined
3. Try to trigger the "HighRequestRate" alert by sending many requests

### Key Alert Concepts

```yaml
- alert: HighRequestRate          # Alert name
  expr: rate(http_requests_total[1m]) > 10  # When to fire
  for: 1m                         # How long condition must be true
  labels:
    severity: warning             # Metadata for routing
  annotations:
    summary: "High request rate"  # Human-readable description
```

---

## Lesson 6: Advanced Topics

### Recording Rules (Performance Optimization)

Add to `prometheus/prometheus.yml`:
```yaml
rule_files:
  - "recording_rules.yml"
```

Create `prometheus/recording_rules.yml`:
```yaml
groups:
  - name: recording_rules
    rules:
      - record: job:http_requests:rate5m
        expr: sum by (job) (rate(http_requests_total[5m]))
```

### Service Discovery

Instead of static targets, use:
- Kubernetes SD
- EC2 SD
- Consul SD
- File SD

### Pushgateway

For batch jobs that can't be scraped:
```bash
echo "batch_job_duration_seconds 25" | curl --data-binary @- http://pushgateway:9091/metrics/job/batch_job
```

---

## Useful PromQL Cheat Sheet

### HTTP Request Metrics
```promql
# Request rate
rate(http_requests_total[5m])

# Error rate
sum(rate(http_requests_total{status=~"5.."}[5m])) / sum(rate(http_requests_total[5m]))

# Latency percentiles
histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m]))
```

### System Metrics (from node-exporter)
```promql
# CPU usage
100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)

# Memory usage
(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100

# Disk usage
(1 - (node_filesystem_avail_bytes / node_filesystem_size_bytes)) * 100
```

### Aggregations
```promql
# Sum
sum(http_requests_total)

# Average
avg(http_requests_total)

# Count
count(http_requests_total)

# Group by label
sum by (endpoint) (rate(http_requests_total[5m]))

# Top 5
topk(5, http_requests_total)
```

---

## Troubleshooting

### Prometheus can't scrape target
1. Check if target is actually running
2. Verify network connectivity (same Docker network)
3. Check `/metrics` endpoint is accessible

### Metrics not appearing
1. Wait 15-30 seconds (scrape interval)
2. Check target status in Prometheus UI
3. Verify metric is being exposed at `/metrics`

### Grafana not showing data
1. Verify datasource is configured correctly
2. Check time range (top right)
3. Test query directly in Prometheus first

---

## Cleanup

Stop all containers:
```bash
docker-compose down
```

Remove all data:
```bash
docker-compose down -v
```

---

## Next Steps

1. **Add your own application** - Instrument a real app with Prometheus client library
2. **Set up AlertManager** - Get notifications (email, Slack, PagerDuty)
3. **Explore Grafana Loki** - Log aggregation (like Prometheus but for logs)
4. **Learn about Thanos/Cortex** - Long-term storage and multi-cluster
5. **Kubernetes monitoring** - Use kube-prometheus-stack

---

## Resources

- [Prometheus Documentation](https://prometheus.io/docs/)
- [PromQL Tutorial](https://prometheus.io/docs/prometheus/latest/querying/basics/)
- [Grafana Tutorials](https://grafana.com/tutorials/)
- [Awesome Prometheus](https://github.com/roaldnefs/awesome-prometheus)

Happy Learning! 🚀
