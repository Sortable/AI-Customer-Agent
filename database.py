import sqlite3
from contextlib import contextmanager
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
DB_PATH = DATA_DIR / "support.db"


@contextmanager
def connect():
    DATA_DIR.mkdir(exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row

    try:
        db.execute("PRAGMA foreign_keys = ON")
        with db:
            yield db
    finally:
        db.close()


def init_db():
    with connect() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS faq (
                id INTEGER PRIMARY KEY,
                topic TEXT NOT NULL,
                question TEXT NOT NULL UNIQUE,
                answer TEXT NOT NULL,
                source_url TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS interaction (
                id INTEGER PRIMARY KEY,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                topic TEXT,
                source_url TEXT,
                score REAL,
                outcome TEXT NOT NULL
                    CHECK (outcome IN ('answered', 'handoff')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS ticket (
                id INTEGER PRIMARY KEY,
                interaction_id INTEGER NOT NULL UNIQUE
                    REFERENCES interaction(id),
                status TEXT NOT NULL DEFAULT 'Mới'
                    CHECK (status IN ('Mới', 'Đã xử lý'))
            );

            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
                    CHECK (role IN ('khach', 'nhan_vien', 'quan_tri')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)


def save_result(question, answer, outcome, topic=None, url=None, score=None):
    with connect() as db:
        result = db.execute("""
            INSERT INTO interaction
                (question, answer, outcome, topic, source_url, score)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (question, answer, outcome, topic, url, score))

        if outcome == "handoff":
            ticket = db.execute(
                "INSERT INTO ticket (interaction_id) VALUES (?)",
                (result.lastrowid,),
            )
            return ticket.lastrowid


if __name__ == "__main__":
    init_db()

    with connect() as db:
        tables = db.execute("""
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

    print("File cơ sở dữ liệu:", DB_PATH)
    print("Các bảng:", ", ".join(row["name"] for row in tables))