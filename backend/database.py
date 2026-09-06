import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv
from mysql.connector import pooling


# Always load the environment file beside this module, regardless of whether
# Flask is started from the repository root or from the backend directory.
load_dotenv(dotenv_path=Path(__file__).with_name(".env"), override=False)


def _database_settings():
    """Read and validate the single MySQL configuration used by the app."""
    try:
        port = int(os.getenv("DB_PORT", "3306"))
    except ValueError as exc:
        raise RuntimeError("DB_PORT must be an integer") from exc

    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": port,
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD"),
        "database": os.getenv("DB_NAME", "vehicle_trouble"),
        "charset": "utf8mb4",
    }


DB_SETTINGS = _database_settings()


def print_database_diagnostic():
    """Print connection identity only. Passwords must never be logged."""
    print(f"DB host: {DB_SETTINGS['host']}")
    print(f"DB port: {DB_SETTINGS['port']}")
    print(f"DB name: {DB_SETTINGS['database']}")


db_pool = None
try:
    print_database_diagnostic()
    db_pool = pooling.MySQLConnectionPool(
        pool_name="vt_pool",
        pool_size=10,
        pool_reset_session=True,
        **DB_SETTINGS,
    )
    print("Database connection pool initialized successfully.")
except mysql.connector.Error as error:
    print(f"Error initializing database connection pool: {error}")


def get_db_connection():
    """Return a pooled connection when available, else make one with the same settings."""
    if db_pool:
        return db_pool.get_connection()
    return mysql.connector.connect(**DB_SETTINGS)


def test_database_connection():
    """Exercise a lightweight connection before starting database-dependent workers."""
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        connection.close()
        print("Database connection test succeeded.")
        return True
    except mysql.connector.Error as error:
        print(f"Database connection test failed: {error}")
        return False
