import sqlite3
from pathlib import Path
from typing import Optional, List
from datetime import datetime
from contextlib import contextmanager

from models.event import Event
from utils.logger import logger
from utils.hashing import generate_event_hash


class Database:
    """SQLite database handler for events."""
    
    def __init__(self, db_path: str = "data/events.db"):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    @contextmanager
    def _get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {str(e)}")
            raise
        finally:
            conn.close()
    
    def _init_db(self):
        """Initialize database schema."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        website TEXT NOT NULL,
                        link TEXT NOT NULL,
                        published_date TEXT,
                        hash TEXT UNIQUE NOT NULL,
                        created_at TEXT NOT NULL
                    )
                """)
                
                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_hash ON events(hash)
                """)
                
                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_website ON events(website)
                """)
                
                logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {str(e)}")
            raise
    
    def save_event(self, event: Event) -> bool:
        """
        Save event to database.
        
        Args:
            event: Event object to save
        
        Returns:
            True if saved successfully, False if duplicate
        """
        event_hash = generate_event_hash(event.title, event.website, event.url)
        created_at = datetime.utcnow().isoformat()
        
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    INSERT INTO events (title, website, link, published_date, hash, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    event.title,
                    event.website,
                    event.url,
                    event.published_date.isoformat() if event.published_date else None,
                    event_hash,
                    created_at
                ))
                logger.info(f"Saved new event: {event.title} from {event.website}")
                return True
        except sqlite3.IntegrityError:
            logger.debug(f"Duplicate event skipped: {event.title}")
            return False
        except Exception as e:
            logger.error(f"Failed to save event: {str(e)}")
            return False
    
    def event_exists(self, title: str, website: str, url: str) -> bool:
        """
        Check if event already exists in database.
        
        Args:
            title: Event title
            website: Source website
            url: Event URL
        
        Returns:
            True if event exists, False otherwise
        """
        event_hash = generate_event_hash(title, website, url)
        
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(
                    "SELECT id FROM events WHERE hash = ?",
                    (event_hash,)
                )
                return cursor.fetchone() is not None
        except Exception as e:
            logger.error(f"Failed to check event existence: {str(e)}")
            return False
    
    def get_events_by_website(self, website: str) -> List[dict]:
        """
        Get all events from a specific website.
        
        Args:
            website: Website name
        
        Returns:
            List of event dictionaries
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM events WHERE website = ? ORDER BY created_at DESC",
                    (website,)
                )
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get events: {str(e)}")
            return []
    
    def get_recent_events(self, hours: int = 24) -> List[dict]:
        """
        Get events from the last N hours.
        
        Args:
            hours: Number of hours to look back
        
        Returns:
            List of event dictionaries
        """
        try:
            cutoff_time = datetime.utcnow().timestamp() - (hours * 3600)
            cutoff_iso = datetime.fromtimestamp(cutoff_time).isoformat()
            
            with self._get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM events WHERE created_at >= ? ORDER BY created_at DESC",
                    (cutoff_iso,)
                )
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get recent events: {str(e)}")
            return []
    
    def get_total_count(self) -> int:
        """
        Get total number of events in database.
        
        Returns:
            Total event count
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM events")
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Failed to get event count: {str(e)}")
            return 0
    
    def clear_all(self):
        """Clear all events from database (use with caution)."""
        try:
            with self._get_connection() as conn:
                conn.execute("DELETE FROM events")
                logger.warning("All events cleared from database")
        except Exception as e:
            logger.error(f"Failed to clear database: {str(e)}")