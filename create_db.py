import sqlite3
import os

DB_PATH = "database/students.db"

os.makedirs("database", exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    roll TEXT NOT NULL,
    email TEXT NOT NULL
)
""")

conn.commit()
conn.close()

print("✅ Database created successfully")
