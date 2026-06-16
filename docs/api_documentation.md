# API Documentation

This project runs two separate API servers:
1. **Mock API** (Port `8001`): Serves paginated data from CSV files.
2. **Analytics API** (Port `8000`): Performs calculations on database records.

---

## 1. Mock API (Port 8001)

Interactive Documentation: [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs)

### GET `/customers`
Returns a paginated list of generated customers.
* **Query Parameters**:
  * `page` (integer, default: 1): Page number.
  * `limit` (integer, default: 1000): Items per page.
* **Example Response**:
  ```json
  {
    "page": 1,
    "limit": 2,
    "total_records": 100000,
    "data": [
      {
        "id": 1,
        "name": "John Smith",
        "email": "john.smith.1@example.com",
        "created_at": "2025-01-15 10:30:00"
      }
    ]
  }
  ```

### GET `/orders`
Returns a paginated list of generated orders.
* **Query Parameters**: Same as `/customers`.

### GET `/refunds`
Returns a paginated list of generated refunds.
* **Query Parameters**: Same as `/customers`.

---

## 2. Analytics API (Port 8000)

Interactive Documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### GET `/analytics/total-orders`
Returns the count of all orders in the database.
* **Response**:
  ```json
  {
    "total_orders": 1000000,
    "execution_time_ms": 12.34
  }
  ```

### GET `/analytics/total-revenue`
Returns the sum of all order amounts.
* **Response**:
  ```json
  {
    "total_revenue": 252654670.03,
    "execution_time_ms": 15.67
  }
  ```

### GET `/analytics/total-refunds`
Returns the sum of all refunded order amounts.
* **Response**:
  ```json
  {
    "total_refunds": 50530934.01,
    "execution_time_ms": 10.45
  }
  ```

### GET `/analytics/net-revenue`
Returns net revenue (`Total Revenue - Total Refunds`).
* **Response**:
  ```json
  {
    "net_revenue": 202123736.02,
    "execution_time_ms": 22.89
  }
  ```

### GET `/analytics/average-order-value`
Returns the average cost per order.
* **Response**:
  ```json
  {
    "average_order_value": 252.65,
    "execution_time_ms": 11.23
  }
  ```

### GET `/analytics/repeat-customer-revenue`
Returns total revenue generated from customers with more than 1 order.
* **Response**:
  ```json
  {
    "repeat_customer_revenue": 252654670.03,
    "execution_time_ms": 569.77
  }
  ```

### GET `/analytics/revenue-trends`
Returns daily revenue trends sorted by date.
* **Response**:
  ```json
  {
    "trends": [
      {
        "date": "2025-01-01",
        "revenue": 12500.50
      }
    ],
    "execution_time_ms": 562.19
  }
  ```

### GET `/analytics/top-customers`
Returns the top 10 customers based on total spending.
* **Response**:
  ```json
  {
    "top_customers": [
      {
        "customer_id": 99199,
        "name": "Nancy Johnson",
        "email": "nancy.johnson.99199@example.com",
        "total_spend": 7583.71
      }
    ],
    "execution_time_ms": 649.02
  }
  ```
