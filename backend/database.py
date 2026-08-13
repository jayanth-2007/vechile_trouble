import os
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv

load_dotenv()

# Initialize MySQL connection pool
try:
    db_pool = mysql.connector.pooling.MySQLConnectionPool(
        pool_name="vt_pool",
        pool_size=10,
        pool_reset_session=True,
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "vehicle_trouble")
    )
    print("Database connection pool initialized successfully.")
except mysql.connector.Error as e:
    print(f"Error initializing database connection pool: {e}")
    # Fallback to single connection if pooling fails
    db_pool = None

def get_db_connection():
    if db_pool:
        return db_pool.get_connection()
    else:
        return mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME", "vehicle_trouble")
        )
