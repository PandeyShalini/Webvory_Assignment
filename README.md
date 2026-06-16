# Webvory Assignment

## Project Overview
This project is a high-performance backend analytics service built to handle large volumes of e-commerce data. In e-commerce applications, analyzing trends and customer behavior is crucial for business growth, but running queries over millions of rows can quickly slow down API response times. 

To solve this problem, this service implements:
1. A reproducible **Data Generator** to create mock customers, orders, and refunds data.
2. Fast and paginated **Mock APIs** to serve the generated data.
3. A reliable **Ingestion Service** to fetch, process, and bulk-load this data into a PostgreSQL database.
4. An optimized **Analytics API** that exposes key metrics (like revenue, trends, and top customers) with high performance.

## Architecture
The system follows a simple, linear data flow:

```mermaid
graph LR
    A[Data Generator] --> B[Mock APIs]
    B --> C[Ingestion Service]
    C --> D[PostgreSQL]
    D --> E[Analytics APIs]
```

1. **Data Generator**: Generates synthetic customer, order, and refund data.
2. **Mock APIs**: Exposes this generated data via paginated GET endpoints to simulate external data sources.
3. **Ingestion Service**: Pulls the paginated data from the Mock APIs and stores it in PostgreSQL using fast bulk-loading techniques.
4. **PostgreSQL**: Stores the relational data securely and provides optimized query access.
5. **Analytics APIs**: Exposes the computed statistics and reports to the frontend or reporting dashboard.

## Project Structure
The project contains the following files:

* **generate_data.py**: Generates realistic CSV datasets for customers, orders, and refunds using a reproducible seed.
* **mock_api.py**: A FastAPI server that reads the CSV files and serves them as paginated HTTP endpoints on port 8001.
* **database.py**: Handles PostgreSQL connection configuration, automatic database creation, schema setup, and connection pooling.
* **ingestion.py**: Fetches the data page-by-page from the Mock APIs and inserts it into PostgreSQL using `psycopg` copy commands.
* **main.py**: The main FastAPI application that hosts the optimized analytics endpoints on port 8000.
* **load_test.py**: A script to simulate multiple concurrent users sending requests to test the server's speed under load.
* **requirements.txt**: Lists the required Python packages for running the project.
* **data/**: Subfolder containing generated CSV files (`customers.csv`, `orders.csv`, `refunds.csv`).
* **docs/**: Subfolder containing detailed project documentation files (Setup Instructions, API Documentation, Architecture Decisions, and Load Test Results).

## Database Design
The PostgreSQL database consists of three tables:

### 1. `customers` Table
Stores details of the registered customers.
* `id` (integer, Primary Key)
* `name` (varchar)
* `email` (varchar)
* `created_at` (timestamp)

### 2. `orders` Table
Stores transaction orders placed by customers.
* `id` (integer, Primary Key)
* `customer_id` (integer, Foreign Key pointing to `customers.id`)
* `amount` (numeric)
* `created_at` (timestamp)

### 3. `refunds` Table
Stores refund details associated with orders.
* `id` (integer, Primary Key)
* `order_id` (integer, Foreign Key pointing to `orders.id`)
* `refund_amount` (numeric)
* `created_at` (timestamp)

### Indexes Used
To make queries run faster, we created indexes on columns that are frequently used in joins or filter conditions:
* **`orders(customer_id)`**: Speeds up joining customers and orders (used in finding top customers and repeat customer revenue).
* **`orders(created_at)`**: Speeds up daily revenue aggregations.
* **`refunds(order_id)`**: Speeds up joining orders and refunds.

## Documentation Directory

Detailed guides and results are organized into separate files inside the [docs/](docs/) directory to prevent duplication:

* 📄 **[Setup Instructions](docs/setup_instructions.md)**: Steps to configure the `.env` file, initialize the Python virtual environment, install dependencies, and run the API servers.
* 📄 **[API Documentation](docs/api_documentation.md)**: Detailed endpoints for both Mock API (Port 8001) and Analytics API (Port 8000) with parameters and response examples.
* 📄 **[Architecture and Optimization Decisions](docs/architecture_and_optimization.md)**: Overview of the bulk COPY ingestion, database schema design, and query performance optimizations.
* 📄 **[Load Test Results](docs/load_test_results.md)**: Performance breakdown, success rates, and query latency measurements under load.

## Scalability Considerations
While the system performs well for the current datasets, here are some simple ways it can scale to even larger data volumes:
* **Pagination**: Exposing metrics and lists with pagination limits prevents the server memory from running out during large data fetches.
* **Database Indexes**: Proper index structures ensure that searching, sorting, and joining tables remains fast as row count grows.
* **Decoupled Layers**: Separating the ingestion layer from the API layer ensures that loading new data doesn't block users from querying analytics.
* **Database Tuning**: We can scale the design to even larger datasets by adjusting PostgreSQL's working memory configurations.

## Conclusion
This assignment demonstrates a complete backend flow for data generation, mock APIs, batch ingestion, and optimized analytics. By leveraging PostgreSQL indexes, psycopg copy commands, and targeted SQL query designs, the service successfully processes and reports metrics over 1 million rows locally.
