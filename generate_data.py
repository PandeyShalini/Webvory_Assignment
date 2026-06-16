import csv
import os
import random
from datetime import datetime, timedelta

def main():
    print("Initializing dataset generation...")
    # Create data directory if it doesn't exist
    os.makedirs("data", exist_ok=True)
    # Set seed for reproducibility
    random.seed(42)

    # Configuration
    NUM_CUSTOMERS = 100000
    NUM_ORDERS = 1000000
    NUM_REFUNDS = 200000

    # Base date context
    start_date = datetime(2025, 1, 1, 0, 0, 0)

    # 1. Generate Customers
    print("Generating 100,000 customers...")
    first_names = ["John", "Jane", "Michael", "Emily", "David", "Sarah", "James", "Jessica", "Robert", "Karen",
                   "William", "Lisa", "Joseph", "Nancy", "Thomas", "Betty", "Daniel", "Sandra", "Matthew", "Ashley"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
                  "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]

    # Store customer creation times to ensure orders are placed after customer signup
    customer_created_times = []

    with open("data/customers.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "name", "email", "created_at"])
        
        for i in range(1, NUM_CUSTOMERS + 1):
            name = f"{random.choice(first_names)} {random.choice(last_names)}"
            email = f"{name.lower().replace(' ', '.')}.{i}@example.com"
            # Spread customer signups over the first 180 days of the year
            signup_offset = random.randint(0, 180 * 24 * 3600)
            created_at = start_date + timedelta(seconds=signup_offset)
            customer_created_times.append(created_at)
            
            writer.writerow([i, name, email, created_at.strftime("%Y-%m-%d %H:%M:%S")])

    print("Customers file generated successfully.")

    # 2. Sample 200,000 unique order IDs to receive refunds
    # This guarantees that each order has at most one refund, and we can validate amounts/dates.
    refund_order_ids_set = set(random.sample(range(1, NUM_ORDERS + 1), NUM_REFUNDS))
    refunded_orders_data = {}  # Store order details for generating refunds later

    # 3. Generate Orders
    print("Generating 1,000,000 orders...")
    with open("data/orders.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "customer_id", "amount", "created_at"])
        
        for i in range(1, NUM_ORDERS + 1):
            customer_id = random.randint(1, NUM_CUSTOMERS)
            cust_signup = customer_created_times[customer_id - 1]
            
            # Orders are placed within 185 days after customer signup
            order_offset = random.randint(0, 185 * 24 * 3600)
            created_at = cust_signup + timedelta(seconds=order_offset)
            
            # Order amount between $5.00 and $500.00
            amount = round(random.uniform(5.0, 500.0), 2)
            
            writer.writerow([i, customer_id, amount, created_at.strftime("%Y-%m-%d %H:%M:%S")])
            
            # If this order is marked for a refund, save its details
            if i in refund_order_ids_set:
                refunded_orders_data[i] = {
                    "amount": amount,
                    "created_at": created_at
                }
                
    print("Orders file generated successfully.")

    # 4. Generate Refunds
    print("Generating 200,000 refunds...")
    with open("data/refunds.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "order_id", "refund_amount", "created_at"])
        
        refund_id = 1
        for order_id, order_info in refunded_orders_data.items():
            order_amount = order_info["amount"]
            order_time = order_info["created_at"]
            
            # Refunds happen between 1 and 30 days after the order
            refund_offset = random.randint(24 * 3600, 30 * 24 * 3600)
            created_at = order_time + timedelta(seconds=refund_offset)
            
            # Refund amount is either full refund (70% chance) or partial refund (30% chance)
            if random.random() < 0.70:
                refund_amount = order_amount
            else:
                refund_amount = round(order_amount * random.uniform(0.1, 0.9), 2)
                
            writer.writerow([refund_id, order_id, refund_amount, created_at.strftime("%Y-%m-%d %H:%M:%S")])
            refund_id += 1

    print("Refunds file generated successfully.")
    print("All datasets generated successfully!")

if __name__ == "__main__":
    main()
