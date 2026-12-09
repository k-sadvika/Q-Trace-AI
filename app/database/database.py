import sqlite3
from pathlib import Path


# Database location
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "q_trace.db"


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    # Customer complaints
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            karma_tier TEXT NOT NULL,
            store_id TEXT NOT NULL,
            product_name TEXT NOT NULL,
            issue_type TEXT NOT NULL,
            description TEXT,
            image_path TEXT,
            image_hash TEXT,
            image_status TEXT NOT NULL DEFAULT 'Pending Review',
            match_score REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Safely add new columns to existing databases
    existing_columns = {
        row["name"]
        for row in cursor.execute(
            "PRAGMA table_info(complaints)"
        ).fetchall()
    }

    if "image_status" not in existing_columns:
        cursor.execute("""
            ALTER TABLE complaints
            ADD COLUMN image_status TEXT NOT NULL
            DEFAULT 'Pending Review'
        """)

    if "match_score" not in existing_columns:
        cursor.execute("""
            ALTER TABLE complaints
            ADD COLUMN match_score REAL
        """)

    # Old Missing Item complaints without photos remain eligible
    cursor.execute("""
        UPDATE complaints
        SET image_status = 'No Image Required'
        WHERE issue_type = 'Missing Item'
          AND image_path IS NULL
    """)

    # Store manager alerts
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            store_id TEXT NOT NULL,
            product_name TEXT NOT NULL,
            issue_type TEXT NOT NULL,
            unique_customer_count INTEGER NOT NULL,
            threshold INTEGER NOT NULL,
            time_window_hours INTEGER NOT NULL,
            status TEXT DEFAULT 'Requires investigation',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Indexes
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_complaint_store_product
        ON complaints (store_id, product_name, issue_type)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_complaint_customer
        ON complaints (customer_id)
    """)

    conn.commit()
    conn.close()


def save_complaint(
    customer_id,
    karma_tier,
    store_id,
    product_name,
    issue_type,
    description=None,
    image_path=None,
    image_hash=None,
    image_status="Pending Review",
    match_score=None
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO complaints (
            customer_id,
            karma_tier,
            store_id,
            product_name,
            issue_type,
            description,
            image_path,
            image_hash,
            image_status,
            match_score
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        customer_id,
        karma_tier,
        store_id,
        product_name,
        issue_type,
        description,
        image_path,
        image_hash,
        image_status,
        match_score
    ))

    conn.commit()
    complaint_id = cursor.lastrowid
    conn.close()

    return complaint_id


def get_all_complaints():
    conn = get_connection()

    records = conn.execute("""
        SELECT *
        FROM complaints
        ORDER BY created_at DESC
    """).fetchall()

    conn.close()

    return records


def get_unique_customer_count(
    store_id,
    product_name,
    issue_type,
    time_window_hours=24
):
    conn = get_connection()

    result = conn.execute("""
        SELECT COUNT(DISTINCT customer_id)
        FROM complaints
        WHERE store_id = ?
          AND product_name = ?
          AND issue_type = ?
          AND created_at >= datetime('now', ?)
          AND image_status IN ('Verified', 'No Image Required')
    """, (
        store_id,
        product_name,
        issue_type,
        f"-{time_window_hours} hours"
    )).fetchone()

    conn.close()

    return result[0]


def save_alert(
    store_id,
    product_name,
    issue_type,
    unique_customer_count,
    threshold=3,
    time_window_hours=24
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO alerts (
            store_id,
            product_name,
            issue_type,
            unique_customer_count,
            threshold,
            time_window_hours
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        store_id,
        product_name,
        issue_type,
        unique_customer_count,
        threshold,
        time_window_hours
    ))

    conn.commit()
    alert_id = cursor.lastrowid
    conn.close()

    return alert_id


def update_alert_count(alert_id, customer_count):
    conn = get_connection()

    conn.execute("""
        UPDATE alerts
        SET unique_customer_count = ?
        WHERE id = ?
    """, (
        customer_count,
        alert_id
    ))

    conn.commit()
    conn.close()


def get_all_alerts():
    conn = get_connection()

    records = conn.execute("""
        SELECT *
        FROM alerts
        ORDER BY created_at DESC
    """).fetchall()

    conn.close()

    return records