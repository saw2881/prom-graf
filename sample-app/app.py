"""
Sample Application with Prometheus Metrics
==========================================

This is a learning app that demonstrates how to expose metrics
that Prometheus can scrape. 

KEY CONCEPTS:
- Counter: Only goes up (requests, errors, etc.)
- Gauge: Can go up and down (temperature, queue size, etc.)
- Histogram: Measures distribution of values (latencies, sizes)
- Summary: Similar to histogram but calculates percentiles

Run this app and visit:
- http://localhost:8000/ - Main page
- http://localhost:8000/metrics - Prometheus metrics endpoint
"""

from flask import Flask, Response, request
from prometheus_client import (
    Counter, Gauge, Histogram, Summary,
    generate_latest, CONTENT_TYPE_LATEST, REGISTRY
)
import random
import time
import threading

app = Flask(__name__)

# ============================================
# LESSON: Define Prometheus Metrics
# ============================================

# COUNTER - Counts things that only increase
# Example: total HTTP requests, errors, etc.
http_requests_total = Counter(
    'http_requests_total',  # Metric name
    'Total HTTP requests',  # Description
    ['method', 'endpoint', 'status']  # Labels for grouping
)

# GAUGE - Value that can go up or down
# Example: current temperature, active users, queue size
active_users = Gauge(
    'active_users',
    'Number of currently active users'
)

queue_size = Gauge(
    'queue_size',
    'Current size of the job queue'
)

# HISTOGRAM - Measures distribution of values
# Example: request latency, response sizes
# Buckets define the ranges for counting
request_latency = Histogram(
    'request_latency_seconds',
    'Request latency in seconds',
    ['endpoint'],
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0]
)

# SUMMARY - Similar to histogram, calculates percentiles
request_size = Summary(
    'request_size_bytes',
    'Request size in bytes'
)

# ============================================
# LESSON: Simulated Metrics (for learning)
# ============================================

def simulate_background_metrics():
    """Background thread that simulates changing metrics"""
    while True:
        # Simulate active users (random fluctuation)
        active_users.set(random.randint(10, 100))
        
        # Simulate queue size (random fluctuation)
        queue_size.set(random.randint(0, 50))
        
        time.sleep(5)

# Start background simulation
simulation_thread = threading.Thread(target=simulate_background_metrics, daemon=True)
simulation_thread.start()

# ============================================
# LESSON: Application Endpoints
# ============================================

@app.route('/')
def home():
    """Main page - increments request counter"""
    start_time = time.time()
    
    # Simulate some work
    time.sleep(random.uniform(0.01, 0.1))
    
    # Record metrics
    http_requests_total.labels(method='GET', endpoint='/', status='200').inc()
    request_latency.labels(endpoint='/').observe(time.time() - start_time)
    request_size.observe(random.randint(100, 1000))
    
    return '''
    <h1>Prometheus Metrics Demo</h1>
    <p>Welcome to the Prometheus learning app!</p>
    <h2>Try these endpoints:</h2>
    <ul>
        <li><a href="/api/users">/api/users</a> - Get users (fast)</li>
        <li><a href="/api/heavy">/api/heavy</a> - Heavy operation (slow)</li>
        <li><a href="/api/error">/api/error</a> - Trigger an error</li>
        <li><a href="/metrics">/metrics</a> - View Prometheus metrics</li>
    </ul>
    <h2>Learning Exercise:</h2>
    <p>Click these links multiple times, then check the /metrics page to see how the counters increase!</p>
    '''

@app.route('/api/users')
def get_users():
    """Fast endpoint - low latency"""
    start_time = time.time()
    
    # Simulate fast DB query
    time.sleep(random.uniform(0.01, 0.05))
    
    http_requests_total.labels(method='GET', endpoint='/api/users', status='200').inc()
    request_latency.labels(endpoint='/api/users').observe(time.time() - start_time)
    
    return {'users': ['Alice', 'Bob', 'Charlie'], 'count': 3}

@app.route('/api/heavy')
def heavy_operation():
    """Slow endpoint - high latency"""
    start_time = time.time()
    
    # Simulate heavy computation
    time.sleep(random.uniform(0.5, 2.0))
    
    http_requests_total.labels(method='GET', endpoint='/api/heavy', status='200').inc()
    request_latency.labels(endpoint='/api/heavy').observe(time.time() - start_time)
    
    return {'result': 'heavy computation complete', 'time': time.time() - start_time}

@app.route('/api/error')
def trigger_error():
    """Error endpoint - for learning about error tracking"""
    start_time = time.time()
    
    # 50% chance of error
    if random.random() < 0.5:
        http_requests_total.labels(method='GET', endpoint='/api/error', status='500').inc()
        request_latency.labels(endpoint='/api/error').observe(time.time() - start_time)
        return {'error': 'Something went wrong!'}, 500
    else:
        http_requests_total.labels(method='GET', endpoint='/api/error', status='200').inc()
        request_latency.labels(endpoint='/api/error').observe(time.time() - start_time)
        return {'message': 'Lucky! No error this time.'}

@app.route('/metrics')
def metrics():
    """Prometheus metrics endpoint - Prometheus scrapes this!"""
    return Response(generate_latest(REGISTRY), mimetype=CONTENT_TYPE_LATEST)

# ============================================
# LESSON: Run the Application
# ============================================

if __name__ == '__main__':
    print("=" * 50)
    print("PROMETHEUS LEARNING APP STARTED")
    print("=" * 50)
    print("Visit http://localhost:8000/ for the main page")
    print("Visit http://localhost:8000/metrics for Prometheus metrics")
    print("=" * 50)
    app.run(host='0.0.0.0', port=8000, debug=False)
