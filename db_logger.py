from datetime import datetime
import sqlite3

DB_PATH = "ilscs_telemetry.db"


def init_db():
  conn = sqlite3.connect(DB_PATH)
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS event_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            floor INTEGER,
            presence_verified BOOLEAN,
            crowd_count INTEGER,
            latency_ms REAL,
            action_taken TEXT
        )
    """)
  conn.commit()
  conn.close()


def log_event(floor, verified, crowd_count, latency, action):
  init_db()
  conn = sqlite3.connect(DB_PATH)
  cursor = conn.cursor()
  cursor.execute(
      """
        INSERT INTO event_logs (timestamp, floor, presence_verified, crowd_count, latency_ms, action_taken)
        VALUES (?, ?, ?, ?, ?, ?)
    """,
      (datetime.now().isoformat(), floor, verified, crowd_count, latency, action),
  )
  conn.commit()
  conn.close()


def get_latest_event():
  init_db()
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row
  cursor = conn.cursor()
  cursor.execute("SELECT * FROM event_logs ORDER BY id DESC LIMIT 1")
  row = cursor.fetchone()
  conn.close()
  return dict(row) if row else None


if __name__ == "__main__":
  init_db()
  log_event(1, True, 2, 1420.5, "DISPATCHED")
  print("Database initialized successfully. Sample log entry created.")
