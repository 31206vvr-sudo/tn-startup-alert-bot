"""
Database service for the TN Startup Alert Bot.

Manages SQLite connections and schema migrations.
"""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator, Optional

from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class DatabaseService:
    """
    Central database service managing SQLite connections.

    Provides connection pooling via context managers and
    automatic schema migration on initialization.
    """

    def __init__(self, db_path: str = "data/bot.db"):
        """
        Initialize the database service.

        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._migrate()
        logger.info(f"Database initialized at: {db_path}")

    @contextmanager
    def get_connection(self) -> Generator[sqlite3.Connection, None, None]:
        """
        Get a database connection with automatic commit/rollback.

        Yields:
            SQLite connection with row factory enabled
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()

    def _migrate(self) -> None:
        """Run database schema migrations."""
        try:
            with self.get_connection() as conn:
                # Users table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        chat_id INTEGER UNIQUE NOT NULL,
                        username TEXT,
                        first_name TEXT,
                        language_code TEXT,
                        is_active INTEGER DEFAULT 1,
                        joined_at TEXT NOT NULL,
                        last_seen TEXT NOT NULL
                    )
                """)
                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_users_chat_id ON users(chat_id)
                """)
                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_users_active ON users(is_active)
                """)

                # Events table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        description TEXT DEFAULT '',
                        website TEXT NOT NULL,
                        link TEXT NOT NULL,
                        published_date TEXT,
                        location TEXT,
                        category TEXT,
                        hash TEXT UNIQUE NOT NULL,
                        created_at TEXT NOT NULL
                    )
                """)
                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_events_hash ON events(hash)
                """)
                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_events_website ON events(website)
                """)
                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_events_created ON events(created_at)
                """)

                # Broadcast log table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS broadcast_log (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        event_id INTEGER,
                        total_users INTEGER,
                        success_count INTEGER,
                        failed_count INTEGER,
                        blocked_count INTEGER,
                        started_at TEXT NOT NULL,
                        completed_at TEXT
                    )
                """)

                # Settings table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS settings (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL
                    )
                """)

                # Insert default settings if not exist
                conn.execute("""
                    INSERT OR IGNORE INTO settings (key, value)
                    VALUES ('last_check', 'never')
                """)

                # Check for migration from old schema
                self._migrate_from_old(conn)

            logger.info("Database schema migration completed successfully")
        except Exception as e:
            logger.error(f"Database migration failed: {e}")
            raise

    def _migrate_from_old(self, conn: sqlite3.Connection) -> None:
        """
        Migrate data from old database if it exists.

        Args:
            conn: Database connection to migrate into
        """
        old_db_path = "data/events.db"
        if not os.path.exists(old_db_path):
            return

        try:
            old_conn = sqlite3.connect(old_db_path)
            old_conn.row_factory = sqlite3.Row
            cursor = old_conn.execute("SELECT * FROM events")

            rows = cursor.fetchall()
            migrated = 0
            for row in rows:
                try:
                    conn.execute("""
                        INSERT OR IGNORE INTO events
                            (title, description, website, link, published_date,
                             location, category, hash, created_at)
                        VALUES (?, ?, '', ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        row['title'],
                        row.get('description', ''),
                        row['website'],
                        row['link'],
                        row.get('published_date'),
                        None,
                        None,
                        row['hash'],
                        row['created_at'],
                    ))
                    migrated += 1
                except Exception:
                    continue

            old_conn.close()
            if migrated > 0:
                logger.info(f"Migrated {migrated} events from old database")

            # Rename old database as backup
            os.rename(old_db_path, old_db_path + ".bak")
            logger.info("Old database renamed to events.db.bak")
        except Exception as e:
            logger.warning(f"Old database migration skipped: {e}")

    def get_setting(self, key: str, default: str = "") -> str:
        """
        Get a setting value from the settings table.

        Args:
            key: Setting key
            default: Default value if key not found

        Returns:
            Setting value or default
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT value FROM settings WHERE key = ?", (key,)
                )
                row = cursor.fetchone()
                return row['value'] if row else default
        except Exception as e:
            logger.error(f"Failed to get setting {key}: {e}")
            return default

    def set_setting(self, key: str, value: str) -> None:
        """
        Set a setting value.

        Args:
            key: Setting key
            value: Setting value
        """
        try:
            with self.get_connection() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
                    (key, value),
                )
        except Exception as e:
            logger.error(f"Failed to set setting {key}: {e}")

    def get_database_size(self) -> int:
        """
        Get the database file size in bytes.

        Returns:
            File size in bytes, or 0 if file doesn't exist
        """
        try:
            return os.path.getsize(self.db_path)
        except OSError:
            return 0

    def close(self) -> None:
        """Clean up database resources."""
        logger.info("Database service closed")