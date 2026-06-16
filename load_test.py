import os
import asyncio
import time
import random
import httpx
from dotenv import load_dotenv

# Load configuration
load_dotenv()

ANALYTICS_API_URL = os.getenv("ANALYTICS_API_URL", "http://127.0.0.1:8000")

# List of analytics endpoints to test
ENDPOINTS = [
    "/analytics/total-orders",
    "/analytics/total-revenue",
    "/analytics/total-refunds",
    "/analytics/net-revenue",
    "/analytics/average-order-value",
    "/analytics/repeat-customer-revenue",
    "/analytics/revenue-trends",
    "/analytics/top-customers"
]

async def send_request(client: httpx.AsyncClient, task_id: int, stats: list):
    """Sends a single request to a random analytics endpoint and records metrics."""
    endpoint = random.choice(ENDPOINTS)
    url = f"{ANALYTICS_API_URL}{endpoint}"
    
    start_time = time.time()
    try:
        response = await client.get(url, timeout=30.0)
        latency = (time.time() - start_time) * 1000  # in milliseconds
        success = response.status_code == 200
        stats.append({
            "task_id": task_id,
            "endpoint": endpoint,
            "latency": latency,
            "success": success,
            "status_code": response.status_code
        })
    except Exception as e:
        latency = (time.time() - start_time) * 1000
        stats.append({
            "task_id": task_id,
            "endpoint": endpoint,
            "latency": latency,
            "success": False,
            "error": str(e)
        })

async def worker(client: httpx.AsyncClient, queue: asyncio.Queue, stats: list):
    """Worker task that consumes jobs from the queue to maintain concurrency."""
    while not queue.empty():
        task_id = await queue.get()
        await send_request(client, task_id, stats)
        queue.task_done()

async def main(num_requests: int = 200, concurrency: int = 15):
    print("==================================================")
    print("           STARTING ANALYTICS LOAD TEST           ")
    print("==================================================")
    print(f"Target Server: {ANALYTICS_API_URL}")
    print(f"Total Requests: {num_requests}")
    print(f"Concurrency Level: {concurrency}")
    print("==================================================\n")

    stats = []
    
    # Initialize a queue with task IDs
    queue = asyncio.Queue()
    for i in range(num_requests):
        await queue.put(i)
        
    start_time = time.time()
    
    # Start async client session
    async with httpx.AsyncClient() as client:
        # Create worker tasks
        workers = [
            asyncio.create_task(worker(client, queue, stats))
            for _ in range(concurrency)
        ]
        
        # Wait for all jobs to be completed
        await queue.join()
        
        # Cancel workers once finished
        for w in workers:
            w.cancel()
            
    total_duration = time.time() - start_time
    
    # Calculate Metrics
    successful_requests = [s for s in stats if s.get("success", False)]
    failed_requests = [s for s in stats if not s.get("success", False)]
    
    latencies = [s["latency"] for s in stats]
    
    if latencies:
        avg_latency = sum(latencies) / len(latencies)
        min_latency = min(latencies)
        max_latency = max(latencies)
        sorted_latencies = sorted(latencies)
        p95_idx = int(len(sorted_latencies) * 0.95)
        p95_latency = sorted_latencies[min(p95_idx, len(sorted_latencies) - 1)]
    else:
        avg_latency = min_latency = max_latency = p95_latency = 0
        
    rps = len(stats) / total_duration if total_duration > 0 else 0
    
    print("------------------ TEST RESULTS ------------------")
    print(f"Total Time Elapsed:    {total_duration:.2f} seconds")
    print(f"Requests Per Second:   {rps:.2f} RPS")
    print(f"Total Requests Sent:   {len(stats)}")
    print(f"Successful Requests:   {len(successful_requests)} ({(len(successful_requests)/len(stats))*100:.1f}%)")
    print(f"Failed Requests:       {len(failed_requests)} ({(len(failed_requests)/len(stats))*100:.1f}%)")
    print("------------------- LATENCIES -------------------")
    print(f"Average Response Time: {avg_latency:.2f} ms")
    print(f"Min Response Time:     {min_latency:.2f} ms")
    print(f"Max Response Time:     {max_latency:.2f} ms")
    print(f"95th Percentile (p95): {p95_latency:.2f} ms")
    print("==================================================")
    
    # Print endpoint latency distribution
    print("\nLatency by Endpoint:")
    endpoint_stats = {}
    for s in stats:
        ep = s["endpoint"]
        if ep not in endpoint_stats:
            endpoint_stats[ep] = []
        endpoint_stats[ep].append(s["latency"])
        
    for ep, lat_list in sorted(endpoint_stats.items()):
        ep_avg = sum(lat_list) / len(lat_list)
        print(f"  {ep:<35} -> Avg: {ep_avg:.2f}ms (Hits: {len(lat_list)})")

if __name__ == "__main__":
    # Run load test
    asyncio.run(main(num_requests=200, concurrency=15))
