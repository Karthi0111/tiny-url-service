
import sqlite3
from pathlib import Path
from contextlib import contextmanager


BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "tinylink.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# Create database connection
def get_connection():

    conn = sqlite3.connect(
        DB_PATH,
        timeout=10
    )

    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# Automatically manage database transactions
@contextmanager
def database_session():

    conn = get_connection()

    try:

        yield conn

        conn.commit()

    except Exception:

        conn.rollback()

        raise

    finally:

        conn.close()


# Initialize database
def initialize_database():

    with database_session() as conn:

        conn.execute("PRAGMA journal_mode = WAL")

        # URL mappings table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS urls (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                original_url TEXT NOT NULL,

                short_code TEXT NOT NULL UNIQUE,

                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                expires_at TEXT,

                click_count INTEGER NOT NULL DEFAULT 0
                    CHECK (click_count >= 0),

                is_active INTEGER NOT NULL DEFAULT 1
                    CHECK (is_active IN (0, 1))

            )
        """)

        # Click tracking table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS click_events (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                url_id INTEGER NOT NULL,

                clicked_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                referrer TEXT,

                FOREIGN KEY (url_id)
                    REFERENCES urls(id)
                    ON DELETE CASCADE

            )
        """)

        # Database indexes
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_original_url
            ON urls(original_url)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_click_url_id
            ON click_events(url_id)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_clicked_at
            ON click_events(clicked_at)
        """)

    print("Database initialized successfully.")


if __name__ == "__main__":

    initialize_database()
