import sqlite3

DB_NAME = "pcod.db"

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

# USERS TABLE (already irundha skip aagum)
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    email TEXT,
    password TEXT
)
""")

# PREDICTIONS TABLE (NEW)
cursor.execute("""
CREATE TABLE IF NOT EXISTS prediction_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    age INTEGER,
    height REAL,
    weight REAL,
    bmi REAL,
    risk_percent REAL,
    risk_level TEXT,
    date TEXT,
    care_plan TEXT
)
""")

# FEEDBACK TABLE (NEW)
cursor.execute("""
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    rating INTEGER,
    comments TEXT,
    date TEXT
)
""")

conn.commit()
conn.close()

print("✅ Database & tables created successfully")
