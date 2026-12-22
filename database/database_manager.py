
import sqlite3
import json
from pathlib import Path
from datetime import datetime


# Database file location
DATABASE_PATH = (
    Path(__file__).resolve().parent / "scan_history.db"
)


def initialize_database():
    """Create the database and scan history table."""

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folder_path TEXT NOT NULL,
            scan_date TEXT NOT NULL,
            total_files INTEGER,
            total_folders INTEGER,
            duplicate_count INTEGER,
            category_summary TEXT
        )
    """)

    connection.commit()
    connection.close()


def save_scan_history(
    folder_path,
    total_files,
    total_folders,
    duplicate_count,
    category_counts
):
    """Save one completed scan into SQLite."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    scan_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    category_summary = json.dumps(category_counts)

    cursor.execute("""
        INSERT INTO scan_history (
            folder_path,
            scan_date,
            total_files,
            total_folders,
            duplicate_count,
            category_summary
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        folder_path,
        scan_date,
        total_files,
        total_folders,
        duplicate_count,
        category_summary
    ))

    connection.commit()
    connection.close()


def get_scan_history():
    """Retrieve all saved scan records."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            folder_path,
            scan_date,
            total_files,
            total_folders,
            duplicate_count,
            category_summary
        FROM scan_history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    connection.close()

    return records
