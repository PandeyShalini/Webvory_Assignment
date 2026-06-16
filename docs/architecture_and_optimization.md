# Architecture and Optimization Decisions

This document details the design choices and database optimizations made to handle 1 million orders and keep API responses fast.

---

## 1. System Architecture
The application is structured into decoupled components to separate concerns and prevent blockages:

```mermaid
graph TD
    A[Data Generator] -->|CSV Files| B[Mock APIs Server]
    B -->|HTTP Requests| C[Ingestion Service]
    C -->|psycopg COPY| D[(PostgreSQL Database)]
    D -->|SQL Queries| E[Analytics APIs Server]
```

* **Data Generator (`generate_data.py`)**: Uses Python's `random` module with a fixed seed (`42`) to produce consistent CSV files.
* **Mock APIs (`mock_api.py`)**: Uses FastAPI to expose the generated CSV records via paginated endpoints on port `8001`, keeping data in memory to respond quickly during ingestion.
* **Ingestion Service (`ingestion.py`)**: Pulls data page-by-page from the Mock API and writes it directly into PostgreSQL.
* **Database Layer (`database.py`)**: Establishes tables, sets indexes, and controls database connections.
* **Analytics API (`main.py`)**: Serves aggregate reports to clients on port `8000`.

---

## 2. Ingestion Optimizations
* **Bulk Ingestion via COPY**: Instead of executing 1.3 million individual `INSERT` SQL statements (which would take hours due to network overhead), we use `psycopg`'s `COPY` protocol. This streams CSV data blocks directly into PostgreSQL, loading the entire dataset in under **35 seconds**.
* **Post-Ingestion ANALYZE**: We run the `ANALYZE` command on all tables immediately after loading data. This updates the query planner's internal table statistics so it selects the most efficient query execution plans.

---

## 3. Database Query & Connection Optimizations
* **psycopg Connection Pool**: Establishing a new TCP connection to PostgreSQL on every HTTP request takes 15–20ms. We implemented `psycopg_pool.ConnectionPool` to maintain a persistent pool of 2–20 reusable connections, removing handshake delays entirely.
* **Session Autocommit**: We configured the connection pool to run in `autocommit = True` mode. Since the Analytics API only performs read-only `SELECT` queries, this prevents PostgreSQL from opening unnecessary write transactions that require automatic rollback when connections return to the pool.
* **Tuned Session Memory (`work_mem = '64MB'`)**: The default PostgreSQL working memory is `4MB`. Sorting or grouping 1 million rows of orders requires more than 4MB, causing PostgreSQL to spill temporary files to disk (which slows queries down). By configuring `SET work_mem = '64MB';` on every pooled connection, we force sorts and aggregates to happen entirely in RAM.
* **Strategic Database Indexing**:
  * `idx_orders_customer_id`: Speeds up joins on customer IDs.
  * `idx_orders_created_at`: Speeds up daily grouping and sorting.
  * `idx_refunds_order_id`: Speeds up order-refund associations.
* **SQL Query Refactoring**:
  * **Repeat Customer Revenue**: Replaced CTEs and aggregation joins with an `EXISTS` semi-join check.
  * **Top Customers**: Structured the query to aggregate, sort, and slice the orders data first inside a subquery *before* performing customer detail joins. This avoids joining 100k customer rows with 1M order rows.
