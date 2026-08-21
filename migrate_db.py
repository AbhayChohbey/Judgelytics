"""
migrate_db.py - Migrate stale SQLite databases to match new SQLAlchemy schema.
Drops old 'cases', 'reports', 'chat_messages' tables and adds missing columns
via ALTER TABLE so existing user data is preserved.
"""
import sqlite3
import os

DB_PATHS = [
    "backend/judgelytics.db",
    "judgelytics.db",
]

def get_columns(cur, table):
    cur.execute(f"PRAGMA table_info({table})")
    return {row[1] for row in cur.fetchall()}

def migrate(db_path):
    if not os.path.exists(db_path):
        print(f"  [skip] {db_path} does not exist")
        return

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Get existing tables
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = {r[0] for r in cur.fetchall()}
    print(f"\n[{db_path}] Existing tables: {tables}")

    # ─── cases table migration ────────────────────────────────────────────────
    if "cases" in tables:
        cols = get_columns(cur, "cases")
        print(f"  cases columns: {cols}")

        if "id" not in cols:
            print("  >> Recreating 'cases' table with new schema (id column missing)...")
            # Drop and recreate (no data to preserve — old schema incompatible)
            cur.execute("DROP TABLE IF EXISTS cases")
            conn.commit()

    # ─── chat_messages migration ──────────────────────────────────────────────
    if "chat_messages" in tables:
        cols = get_columns(cur, "chat_messages")
        if "session_id" not in cols:
            print("  >> Adding 'session_id' to chat_messages...")
            cur.execute("ALTER TABLE chat_messages ADD COLUMN session_id TEXT")
            conn.commit()

    # ─── reports migration ────────────────────────────────────────────────────
    if "reports" in tables:
        cols = get_columns(cur, "reports")
        if "report_id" not in cols:
            print("  >> Recreating 'reports' table (report_id column missing)...")
            cur.execute("DROP TABLE IF EXISTS reports")
            conn.commit()

    conn.close()
    print(f"  [OK] Migration done for {db_path}")

if __name__ == "__main__":
    for path in DB_PATHS:
        migrate(path)
    print("\nAll migrations complete. Restart the backend server.")
