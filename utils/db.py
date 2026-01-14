import sqlite3
import os

DB_PATH = "data/bot.db"

def init_db():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TEXT,
            time TEXT,
            guests INTEGER,
            name TEXT,
            phone TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            items TEXT,
            total INTEGER,
            name TEXT,
            phone TEXT,
            address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_booking(data):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO bookings (user_id, date, time, guests, name, phone, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (data["user_id"], data["date"], data["time"], data["guests"],
          data["name"], data["phone"], data["notes"]))
    conn.commit()
    conn.close()

def save_order(data):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO orders (user_id, items, total, name, phone, address)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (data["user_id"], str(data["items"]), data["total"],
          data["name"], data["phone"], data["address"]))
    conn.commit()
    conn.close()