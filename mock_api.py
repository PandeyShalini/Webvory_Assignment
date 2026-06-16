import csv
import os
from fastapi import FastAPI, Query, HTTPException

app = FastAPI(title="Mock APIs Server")

# In-memory store for fast paginated retrieval
customers_db = []
orders_db = []
refunds_db = []

@app.on_event("startup")
def load_csv_data():
    global customers_db, orders_db, refunds_db
    
    # Check if files exist
    if not (os.path.exists("data/customers.csv") and os.path.exists("data/orders.csv") and os.path.exists("data/refunds.csv")):
        raise RuntimeError("CSV files not found. Please run generate_data.py first.")

    print("Loading customers.csv into memory...")
    with open("data/customers.csv", mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        customers_db = [
            {
                "id": int(row["id"]),
                "name": row["name"],
                "email": row["email"],
                "created_at": row["created_at"]
            }
            for row in reader
        ]

    print("Loading orders.csv into memory...")
    with open("data/orders.csv", mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        orders_db = [
            {
                "id": int(row["id"]),
                "customer_id": int(row["customer_id"]),
                "amount": float(row["amount"]),
                "created_at": row["created_at"]
            }
            for row in reader
        ]

    print("Loading refunds.csv into memory...")
    with open("data/refunds.csv", mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        refunds_db = [
            {
                "id": int(row["id"]),
                "order_id": int(row["order_id"]),
                "refund_amount": float(row["refund_amount"]),
                "created_at": row["created_at"]
            }
            for row in reader
        ]
        
    print(f"Loaded: {len(customers_db)} customers, {len(orders_db)} orders, {len(refunds_db)} refunds.")

def paginate_data(dataset, page: int, limit: int):
    total_records = len(dataset)
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    
    if start_idx >= total_records:
        data = []
    else:
        data = dataset[start_idx:end_idx]
        
    return {
        "page": page,
        "limit": limit,
        "total_records": total_records,
        "data": data
    }

@app.get("/customers")
def get_customers(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(1000, ge=1, le=100000, description="Items per page")
):
    return paginate_data(customers_db, page, limit)

@app.get("/orders")
def get_orders(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(1000, ge=1, le=100000, description="Items per page")
):
    return paginate_data(orders_db, page, limit)

@app.get("/refunds")
def get_refunds(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(1000, ge=1, le=100000, description="Items per page")
):
    return paginate_data(refunds_db, page, limit)
