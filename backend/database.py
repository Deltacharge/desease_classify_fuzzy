"""
Database Module
===============
SQLite database setup with schema creation and helper functions.
"""

import sqlite3
import os
from datetime import datetime
from .config import DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    """Get a database connection with row factory."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_database():
    """Initialize database tables."""
    conn = get_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            full_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Predictions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            fever REAL NOT NULL,
            cough REAL NOT NULL,
            headache REAL NOT NULL,
            fatigue REAL NOT NULL,
            age REAL,
            oxygen REAL,
            heart_rate REAL,
            risk_score REAL NOT NULL,
            risk_level TEXT NOT NULL,
            disease TEXT NOT NULL,
            explanation TEXT,
            rules_fired TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')

    # Create indexes
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_predictions_user_id
        ON predictions(user_id)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_predictions_created_at
        ON predictions(created_at DESC)
    ''')

    conn.commit()
    conn.close()


def dict_from_row(row):
    """Convert a sqlite3.Row to a dictionary."""
    if row is None:
        return None
    return dict(row)
