"""
db.py – MySQL database connection helper for BugBuster.
Uses mysql-connector-python with environment variables from .env file.
"""

import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Return a new MySQL connection to the bugtracker database."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "bugtracker")
    )
