"""
Event repository for the TN Startup Alert Bot.

Handles all database operations related to events.
"""

from datetime import datetime
from typing import List, Optional

from bot.database.database import DatabaseService
from bot.models.event import Event
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class EventRepository:
    """
    Repository for event database operations.

    Provides efficient queries for event storage and retrieval
    with built-in duplicate detection.
    """

    def __init__(self, db: DatabaseService):
        """
        Initialize the repository.

        Args:
            db: Database service instance
        """
        self.db = db

    def _generate_hash(self, title: str, website: str, url: str) -> str:
        """
        Generate a hash for duplicate detection.

        Args:
            title: Event title
            website: Source website
            url: Event URL

        Returns:
            SHA256 hash string
        """
        import hashlib
        hash_input = f"{title.strip().lower()}|{website.strip().lower()}|{url.strip().lower()}"
        return hashlib.sha256(hash_input.encode('utf-8')).hexdigest()

    def save_event(self, event: Event) -> Optional[Event]:
        """
        Save a new event to the database.

        Args:
            event: Event to save

        Returns:
            Saved Event with ID populated, or None if duplicate
        """
        event_hash = event.hash_value or self._generate_hash(
            event.title, event.website, event.url
        )
        created_at = event.created_at or datetime.utcnow()

        try:
            with self.db.get_connection() as conn:
                conn.execute("""
                    INSERT INTO events
                        (title, description, website, link, published_date,
                         location, category, hash, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    event.title,
                    event.description,
                    event.website,
                    event.url,
                    event.published_date.isoformat() if event.published_date else None,
                    event.location,
                    event.category,
                    event_hash,
                    created_at.isoformat(),
                ))

                # Fetch the saved event
                cursor = conn.execute(
                    "SELECT * FROM events WHERE hash = ?", (event_hash,)
                )
                saved = Event.from_dict(dict(cursor.fetchone()))
                logger.info(f"New event saved: {event.title} from {event.website}")
                return saved

        except Exception as e:
            error_str = str(e)
            if "UNIQUE" in error_str:
                logger.debug(f"Duplicate event skipped: {event.title}")
                return None
            logger.error(f"Failed to save event: {e}")
            return None

    def event_exists(self, title: str, website: str, url: str) -> bool:
        """
        Check if an event already exists in the database.

        Args:
            title: Event title
            website: Source website
            url: Event URL

        Returns:
            True if event exists, False otherwise
        """
        event_hash = self._generate_hash(title, website, url)
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT id FROM events WHERE hash = ?", (event_hash,)
                )
                return cursor.fetchone() is not None
        except Exception as e:
            logger.error(f"Failed to check event existence: {e}")
            return False

    def get_events_by_website(self, website: str) -> List[Event]:
        """
        Get all events from a specific website.

        Args:
            website: Website name

        Returns:
            List of Event objects
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM events WHERE website = ? ORDER BY created_at DESC",
                    (website,),
                )
                return [Event.from_dict(dict(row)) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get events by website: {e}")
            return []

    def get_recent_events(self, hours: int = 24) -> List[Event]:
        """
        Get events from the last N hours.

        Args:
            hours: Number of hours to look back

        Returns:
            List of recent Event objects
        """
        try:
            cutoff = datetime.utcnow().timestamp() - (hours * 3600)
            cutoff_iso = datetime.fromtimestamp(cutoff).isoformat()
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM events WHERE created_at >= ? ORDER BY created_at DESC",
                    (cutoff_iso,),
                )
                return [Event.from_dict(dict(row)) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get recent events: {e}")
            return []

    def get_total_count(self) -> int:
        """
        Get total number of events in database.

        Returns:
            Total event count
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM events")
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Failed to get event count: {e}")
            return 0

    def get_new_events_since(self, last_check: str) -> List[Event]:
        """
        Get events created since a given timestamp.

        Args:
            last_check: ISO datetime string of last check time

        Returns:
            List of new Event objects
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM events WHERE created_at > ? ORDER BY created_at ASC",
                    (last_check,),
                )
                return [Event.from_dict(dict(row)) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get new events: {e}")
            return []

    def get_last_event_time(self) -> Optional[str]:
        """
        Get the creation time of the most recent event.

        Returns:
            ISO datetime string or None if no events
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT created_at FROM events ORDER BY created_at DESC LIMIT 1"
                )
                row = cursor.fetchone()
                return row['created_at'] if row else None
        except Exception as e:
            logger.error(f"Failed to get last event time: {e}")
            return None