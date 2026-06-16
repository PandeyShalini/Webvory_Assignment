import os
import time
import httpx
from dotenv import load_dotenv
import database

# Load configuration
load_dotenv()

MOCK_API_URL = os.getenv("MOCK_API_URL", "http://127.0.0.1:8001")
BATCH_SIZE = 50000  # Large page size for efficient ingestion with fewer HTTP roundtrips

def ingest_table(endpoint: str, table_name: str, fields: list, mapper_func):
    """
   
Fetch data from the paginated mock API and load it into PostgreSQL.

    """
    print(f"\n--- Ingesting table '{table_name}' from {endpoint} ---")
    start_time = time.time()
    
    conn = database.get_db_connection()
    page = 1
    total_rows_ingested = 0
    
    # We use a client session for HTTP connection pooling
    with httpx.Client(timeout=60.0) as client:
        while True:
            url = f"{MOCK_API_URL}/{endpoint}?page={page}&limit={BATCH_SIZE}"
            try:
                response = client.get(url)
                response.raise_for_status()
            except Exception as e:
                print(f"HTTP Request failed at page {page}: {e}")
                break
                
            payload = response.json()
            records = payload.get("data", [])
            total_records = payload.get("total_records", 0)
            
            if not records:
                break
                
            # Perform bulk insert using psycopg COPY
            copy_query = f"COPY {table_name} ({', '.join(fields)}) FROM STDIN"
            with conn.cursor() as cur:
                with cur.copy(copy_query) as copy:
                    for record in records:
                        copy.write_row(mapper_func(record))
                conn.commit()
                
            total_rows_ingested += len(records)
            print(f"Page {page}: Ingested {total_rows_ingested}/{total_records} rows...")
            
            if total_rows_ingested >= total_records:
                break
                
            page += 1
            
    conn.close()
    duration = time.time() - start_time
    print(f"Successfully loaded '{table_name}': {total_rows_ingested} records in {duration:.2f}s.")
    return total_rows_ingested

def main():
    print("Starting Ingestion Service...")
    start_all = time.time()
    
    # 1. Reset the database to prevent duplicate key errors and start clean
    try:
        database.reset_db()
    except Exception as e:
        print(f"Failed to reset database: {e}")
        print("Please verify PostgreSQL is running and credentials in .env are correct.")
        return

    # 2. Ingest Customers (Dependencies: None)
    customer_fields = ["id", "name", "email", "created_at"]
    customer_mapper = lambda r: (r["id"], r["name"], r["email"], r["created_at"])
    ingest_table("customers", "customers", customer_fields, customer_mapper)
    
    # 3. Ingest Orders (Dependencies: Customers)
    order_fields = ["id", "customer_id", "amount", "created_at"]
    order_mapper = lambda r: (r["id"], r["customer_id"], r["amount"], r["created_at"])
    ingest_table("orders", "orders", order_fields, order_mapper)
    
    # 4. Ingest Refunds (Dependencies: Orders)
    refund_fields = ["id", "order_id", "refund_amount", "created_at"]
    refund_mapper = lambda r: (r["id"], r["order_id"], r["refund_amount"], r["created_at"])
    ingest_table("refunds", "refunds", refund_fields, refund_mapper)
    
    # 5. Run ANALYZE on all tables to update PostgreSQL statistics
    print("\nRunning ANALYZE on tables to update database optimizer statistics...")
    try:
        conn = database.get_db_connection()
        with conn.cursor() as cur:
            cur.execute("ANALYZE customers;")
            cur.execute("ANALYZE orders;")
            cur.execute("ANALYZE refunds;")
            conn.commit()
        conn.close()
        print("Database statistics updated successfully.")
    except Exception as e:
        print(f"Warning: Failed to run ANALYZE: {e}")
    
    duration_all = time.time() - start_all
    print(f"\n==================================================")
    print(f"Ingestion Service completed in {duration_all:.2f} seconds.")
    print(f"==================================================")

if __name__ == "__main__":
    main()
