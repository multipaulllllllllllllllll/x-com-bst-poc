import sqlite3
import os

db_path = "/home/yollama/trading-cards/trading_cards.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Minimal schema for MVP Part 1
cursor.execute("""
CREATE TABLE IF NOT EXISTS stacks (
    stack_id INTEGER PRIMARY KEY,
    date TEXT,
    price TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stack_id INTEGER,
    label TEXT,
    file_path TEXT UNIQUE,
    media_id TEXT,
    uploaded_at TIMESTAMP,
    status TEXT DEFAULT 'pending',
    FOREIGN KEY(stack_id) REFERENCES stacks(stack_id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stack_id INTEGER,
    photo_id INTEGER,
    post_id TEXT,
    posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(stack_id) REFERENCES stacks(stack_id),
    FOREIGN KEY(photo_id) REFERENCES photos(id)
)
""")

conn.commit()
conn.close()
print(f"Database created at {db_path}")
