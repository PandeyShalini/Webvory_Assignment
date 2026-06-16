import os
import psycopg
from psycopg_pool import ConnectionPool
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_NAME = os.getenv("DB_NAME", "analytics_db")

# Global pool instance
_pool = None

def configure_conn(conn):
    """Callback to configure every new connection created in the pool."""
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute("SET work_mem = '64MB';")

def get_db_pool():
    """Initializes and returns the global database connection pool."""
    global _pool
    if _pool is None:
        conninfo = f"host={DB_HOST} port={DB_PORT} user={DB_USER} password={DB_PASSWORD} dbname={DB_NAME}"
        _pool = ConnectionPool(
            conninfo=conninfo,
            min_size=2,
            max_size=20,
            open=True,
            configure=configure_conn
        )
    return _pool

class PooledConnectionWrapper:
    """Wrapper around connection acquired from psycopg pool to behave like a standard connection."""
    def __init__(self, pool, conn):
        self._pool = pool
        self._conn = conn

    def cursor(self, *args, **kwargs):
        return self._conn.cursor(*args, **kwargs)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        # Return connection back to the pool instead of closing the physical connection!
        if self._conn:
            self._pool.putconn(self._conn)
            self._conn = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def __getattr__(self, name):
        # Delegate any other method/property calls to the actual connection object
        return getattr(self._conn, name)

def create_database_if_not_exists():
    """Connects to default 'postgres' database and creates the target database if it doesn't exist."""
    try:
        conn = psycopg.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            dbname="postgres",
            autocommit=True
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (DB_NAME,))
            exists = cur.fetchone()
            if not exists:
                print(f"Database '{DB_NAME}' does not exist. Creating database...")
                cur.execute(f"CREATE DATABASE {DB_NAME};")
            else:
                print(f"Database '{DB_NAME}' already exists.")
        conn.close()
    except Exception as e:
        print(f"Warning: Could not check or create database automatically: {e}")

def get_db_connection():
    """Acquires and returns a pooled connection wrapper from the global connection pool."""
    pool = get_db_pool()
    conn = pool.getconn()
    
    # Configure work_mem immediately after acquiring from pool as required
    with conn.cursor() as cur:
        cur.execute("SET work_mem = '64MB';")
        
    return PooledConnectionWrapper(pool, conn)

def create_tables():
    """Creates tables and indexes in the PostgreSQL database if they do not exist."""
    create_database_if_not_exists()
    conn = get_db_connection()
    with conn.cursor() as cur:
        # Create customers table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL,
                created_at TIMESTAMP NOT NULL
            );
        """)
        
        # Create orders table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INT PRIMARY KEY,
                customer_id INT REFERENCES customers(id),
                amount NUMERIC(10, 2) NOT NULL,
                created_at TIMESTAMP NOT NULL
            );
        """)
        
        # Create refunds table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS refunds (
                id INT PRIMARY KEY,
                order_id INT REFERENCES orders(id),
                refund_amount NUMERIC(10, 2) NOT NULL,
                created_at TIMESTAMP NOT NULL
            );
        """)
        
        # Create indexes
        print("Creating indexes...")
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_orders_customer_id ON orders(customer_id);
        """)
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at);
        """)
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_refunds_order_id ON refunds(order_id);
        """)
        
        conn.commit()
    conn.close()
    print("Database tables and indexes set up successfully.")

def reset_db():
    """Drops all tables (if they exist) and recreates them fresh."""
    conn = get_db_connection()
    with conn.cursor() as cur:
        print("Dropping existing tables...")
        cur.execute("DROP TABLE IF EXISTS refunds CASCADE;")
        cur.execute("DROP TABLE IF EXISTS orders CASCADE;")
        cur.execute("DROP TABLE IF EXISTS customers CASCADE;")
        conn.commit()
    conn.close()
    create_tables()

if __name__ == "__main__":
    # Test connection and create tables
    try:
        print(f"Connecting to database '{DB_NAME}' on {DB_HOST}:{DB_PORT}...")
        create_tables()
    except Exception as e:
        print(f"Database connection or creation failed: {e}")
        print("\nNote: Please make sure your PostgreSQL server is running and configured correctly in .env.")
