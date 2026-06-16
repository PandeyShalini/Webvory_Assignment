# Setup Instructions

This document provides a guide to setting up and running the Backend Engineering assignment on your local machine.

---

## Prerequisites
Ensure the following software is installed on your local computer:
1. **Python** (version 3.10 or higher)
2. **PostgreSQL** (version 14 or higher)

---

## Step 1: Configure Environment Variables
Create a file named `.env` in the root directory (`p:\Assignment of Backend\.env`) and add your database configuration:

```env
DB_HOST=127.0.0.1
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_NAME=analytics_db

MOCK_API_URL=http://127.0.0.1:8001
ANALYTICS_API_URL=http://127.0.0.1:8000
```

---

## Step 2: Create a Virtual Environment
Isolate the project dependencies by creating a python virtual environment:

### On Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### On macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

---

## Step 3: Install Dependencies
Install all required libraries using `pip`:

```bash
pip install -r requirements.txt
```

---

## Step 4: Run the Application Components

### 1. Generate the CSV Datasets
Run the generator script to create the synthetic datasets:
```bash
python generate_data.py
```
This generates:
* `customers.csv` (100,000 records)
* `orders.csv` (1,000,000 records)
* `refunds.csv` (200,000 records)

### 2. Start the Mock API Server
Start the Mock API on port `8001` so the ingestion service can pull from it:
```bash
python -m uvicorn mock_api:app --port 8001
```

### 3. Run the Ingestion Service
Execute the ingestion script to create tables, indexes, and load data from the Mock API into PostgreSQL:
```bash
python ingestion.py
```

### 4. Start the Analytics API Server
Start the main Analytics API on port `8000`:
```bash
python -m uvicorn main:app --port 8000
```
To leverage connection pooling under load, it is recommended to run the server with multiple workers if supported by your OS:
```bash
python -m uvicorn main:app --port 8000 --workers 4
```
