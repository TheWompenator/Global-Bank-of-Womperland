import sqlite3

conn = sqlite3.connect("bank.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS holders (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    pin_hash TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts (
    id TEXT PRIMARY KEY,
    holder_id TEXT NOT NULL,
    title TEXT NOT NULL,
    balance INTEGER NOT NULL,

    FOREIGN KEY(holder_id) REFERENCES holders(id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    origin_account_id TEXT,
    destination_account_id TEXT,
    amount INTEGER NOT NULL,
    timestamp TEXT NOT NULL,
    description TEXT,

    FOREIGN KEY(origin_account_id) REFERENCES accounts(id),
    FOREIGN KEY(destination_account_id) REFERENCES accounts(id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS admins (
    id TEXT PRIMARY KEY,
    pin_hash TEXT NOT NULL
)
""")

conn.commit()
conn.close()