"""
User repository for the TN Startup Alert Bot.

Handles all database operations related to users.
"""

from datetime import datetime
from typing import List, Optional

from bot.database.database import DatabaseService
from bot.models.user import User
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class UserRepository:
    """
    Repository for user database operations.

    Provides CRUD operations for the users table with
    efficient queries for large user bases.
    """

    def __init__(self, db: DatabaseService):
        """
        Initialize the repository.

        Args:
            db: Database service instance
        """
        self.db = db

    def upsert_user(
        self,
        chat_id: int,
        username: Optional[str] = None,
        first_name: Optional[str] = None,
        language_code: Optional[str] = None,
    ) -> User:
        """
        Insert a new user or update an existing one.

        If user exists, updates last_seen and reactivates if inactive.
        If user is new, creates a fresh record.

        Args:
            chat_id: Telegram chat ID
            username: Telegram username
            first_name: User's first name
            language_code: Language code

        Returns:
            The User object after upsert
        """
        now = datetime.utcnow().isoformat()

        try:
            with self.db.get_connection() as conn:
                # Check if user exists
                cursor = conn.execute(
                    "SELECT * FROM users WHERE chat_id = ?", (chat_id,)
                )
                existing = cursor.fetchone()

                if existing:
                    # Update existing user
                    conn.execute("""
                        UPDATE users
                        SET username = ?,
                            first_name = ?,
                            language_code = ?,
                            is_active = 1,
                            last_seen = ?
                        WHERE chat_id = ?
                    """, (
                        username,
                        first_name,
                        language_code,
                        now,
                        chat_id,
                    ))
                    logger.info(
                        f"User updated: {chat_id} "
                        f"(was previously {'active' if existing['is_active'] else 'inactive'})"
                    )
                else:
                    # Insert new user
                    conn.execute("""
                        INSERT INTO users
                            (chat_id, username, first_name, language_code,
                             is_active, joined_at, last_seen)
                        VALUES (?, ?, ?, ?, 1, ?, ?)
                    """, (
                        chat_id,
                        username,
                        first_name,
                        language_code,
                        now,
                        now,
                    ))
                    logger.info(f"New user subscribed: {chat_id} (@{username or 'no_username'})")

                # Return the user
                cursor = conn.execute(
                    "SELECT * FROM users WHERE chat_id = ?", (chat_id,)
                )
                return User.from_dict(dict(cursor.fetchone()))

        except Exception as e:
            logger.error(f"Failed to upsert user {chat_id}: {e}")
            raise

    def get_active_users(self) -> List[User]:
        """
        Get all active (subscribed) users.

        Returns:
            List of active User objects
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM users WHERE is_active = 1 ORDER BY joined_at"
                )
                return [User.from_dict(dict(row)) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get active users: {e}")
            return []

    def get_user_by_chat_id(self, chat_id: int) -> Optional[User]:
        """
        Get a user by their chat ID.

        Args:
            chat_id: Telegram chat ID

        Returns:
            User object or None if not found
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT * FROM users WHERE chat_id = ?", (chat_id,)
                )
                row = cursor.fetchone()
                return User.from_dict(dict(row)) if row else None
        except Exception as e:
            logger.error(f"Failed to get user {chat_id}: {e}")
            return None

    def update_last_seen(self, chat_id: int) -> None:
        """
        Update the last_seen timestamp for a user.

        Args:
            chat_id: Telegram chat ID
        """
        now = datetime.utcnow().isoformat()
        try:
            with self.db.get_connection() as conn:
                conn.execute(
                    "UPDATE users SET last_seen = ? WHERE chat_id = ?",
                    (now, chat_id),
                )
        except Exception as e:
            logger.error(f"Failed to update last_seen for {chat_id}: {e}")

    def set_active(self, chat_id: int, active: bool) -> bool:
        """
        Set a user's active status.

        Args:
            chat_id: Telegram chat ID
            active: True to subscribe, False to unsubscribe

        Returns:
            True if user was found and updated, False otherwise
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    "UPDATE users SET is_active = ? WHERE chat_id = ?",
                    (1 if active else 0, chat_id),
                )
                updated = cursor.rowcount > 0
                if updated:
                    status = "subscribed" if active else "unsubscribed"
                    logger.info(f"User {chat_id} {status}")
                return updated
        except Exception as e:
            logger.error(f"Failed to set active status for {chat_id}: {e}")
            return False

    def get_total_count(self) -> int:
        """
        Get total number of users.

        Returns:
            Total user count
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM users")
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Failed to get total user count: {e}")
            return 0

    def get_active_count(self) -> int:
        """
        Get number of active (subscribed) users.

        Returns:
            Active user count
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT COUNT(*) FROM users WHERE is_active = 1"
                )
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Failed to get active user count: {e}")
            return 0

    def get_inactive_count(self) -> int:
        """
        Get number of inactive (unsubscribed) users.

        Returns:
            Inactive user count
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT COUNT(*) FROM users WHERE is_active = 0"
                )
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Failed to get inactive user count: {e}")
            return 0

    def user_exists(self, chat_id: int) -> bool:
        """
        Check if a user exists in the database.

        Args:
            chat_id: Telegram chat ID

        Returns:
            True if user exists, False otherwise
        """
        return self.get_user_by_chat_id(chat_id) is not None