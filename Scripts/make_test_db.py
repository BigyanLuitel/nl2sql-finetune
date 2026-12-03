import sqlite3
from pathlib import Path

Path("data").mkdir(exist_ok=True)

conn = sqlite3.connect("data/test.db")
conn.execute("CREATE TABLE IF NOT EXISTS students (name TEXT, age INTEGER)")
conn.execute("DELETE FROM students")
conn.executemany(
    "INSERT INTO students VALUES (?, ?)",
    [("Ram", 20), ("Sita", 22), ("Hari", 19)],
)
conn.commit()
conn.close()
print("Created data/test.db")