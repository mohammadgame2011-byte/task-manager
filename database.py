
import sqlite3
from pathlib import Path

# مسیر ثابت دیتابیس
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "tasks.db"


def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
    finally:
        conn.close()


def init_db():

    with sqlite3.connect(DATABASE_PATH) as conn:

        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")

        # ساخت جدول کاربران
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                hashed_password TEXT NOT NULL
            )
        """)

        # ساخت جدول وظایف
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done BOOLEAN NOT NULL DEFAULT 0,
                user_id INTEGER NOT NULL
                    REFERENCES users(id)
            )
        """)

        # بررسی ستون‌های جدول tasks
        columns = conn.execute(
            "PRAGMA table_info(tasks)"
        ).fetchall()

        column_names = [
            column["name"] for column in columns
        ]

        # سازگاری با دیتابیس نسخه قدیمی
        if "user_id" not in column_names:

            conn.execute("""
                ALTER TABLE tasks
                ADD COLUMN user_id INTEGER
                REFERENCES users(id)
            """)

        # ایجاد ایندکس برای جست‌وجوی سریع‌تر
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_tasks_user_id
            ON tasks(user_id)
        """)

        conn.commit()
