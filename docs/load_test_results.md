# Load Test Results

This document records the performance metrics of the Analytics API server under load testing.

---

## Test Configuration
The load test was executed using the `load_test.py` script with the following parameters:
* **Target Server**: `http://127.0.0.1:8000`
* **Total Requests Sent**: 200
* **Concurrency Level**: 15 parallel users
* **Workload**: Randomly selected requests across all 8 analytics endpoints

---

## Performance Summary
* **Total Time Elapsed**: 41.33 seconds
* **Requests Per Second**: 4.84 RPS
* **Successful Requests**: 200 / 200 (100.0%)
* **Failed Requests**: 0 / 200 (0.0%)
* **Average Response Time**: 2271.00 ms
* **Minimum Response Time**: 33.21 ms
* **Maximum Response Time**: 12314.27 ms
* **95th Percentile (P95) Latency**: 9134.00 ms

---

## Endpoint Performance Breakdown

Under parallel load, the average latencies recorded for each endpoint were:

| Endpoint | Average Latency (ms) | Notes / Observations |
| :--- | :---: | :--- |
| `/analytics/total-refunds` | 337.33 | Rapid index/aggregate lookup on refunds. |
| `/analytics/total-revenue` | 396.46 | Fast sequential aggregation over orders. |
| `/analytics/total-orders` | 502.22 | Fast row count aggregate over orders. |
| `/analytics/average-order-value` | 684.41 | Evaluates average orders, fully in-memory. |
| `/analytics/net-revenue` | 785.63 | Combines orders and refunds aggregations. |
| `/analytics/repeat-customer-revenue` | 1392.86 | Employs optimized `EXISTS` check. |
| `/analytics/revenue-trends` | 7301.36 | Full 1M order date-grouping sequential scan. |
| `/analytics/top-customers` | 10275.89 | Heaviest aggregate query (1M orders grouped by customer). |

---

## Performance Assessment
* **Single-User Performance**: In isolated testing, the heaviest database queries execute very quickly:
  * **Revenue Trends**: ~1059 ms
  * **Top Customers**: ~555 ms
* **Concurrency Behavior**: When running 15 parallel requests concurrently against 4 CPU-bound worker processes, queuing delays naturally increase. However, the system maintained a 100% success rate with zero HTTP timeouts or database pool connection drops.
