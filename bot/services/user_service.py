"""
User service for the TN Startup Alert Bot.

Manages user subscriptions and profile operations.
"""

from typing import Optional

from bot.database.user_repository import UserRepository
from bot.models.user import User
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class UserService:
    """
    Service for user management operations.

    Handles subscription, unsubscription, and user profile operations.
    This service knows nothing about Telegram - it only works with the User model.
    """

    def __init__(self, user_repo: UserRepository):
        """
        Initialize the user service.

        Args:
            user_repo: User repository instance
        """
        self.user_repo = user_repo

    def subscribe_user(
        self,
        chat_id: int,
        username: Optional[str] = None,
        first_name: Optional[str] = None,
        language_code: Optional[str] = None,
    ) -> User:
        """
        Subscribe a user to event notifications.

        Creates a new user or reactivates an existing one.

        Args:
            chat_id: Telegram chat ID
            username: Telegram username
            first_name: User's first name
            language_code: Language code

        Returns:
            The subscribed User object
        """
        logger.info(f"Subscribing user: chat_id={chat_id}, username={username}")
        return self.user_repo.upsert_user(
            chat_id=chat_id,
            username=username,
            first_name=first_name,
            language_code=language_code,
        )

    def unsubscribe_user(self, chat_id: int) -> bool:
        """
        Unsubscribe a user from event notifications.

        Sets is_active to False without deleting the user record.

        Args:
            chat_id: Telegram chat ID

        Returns:
            True if user was found and unsubscribed, False otherwise
        """
        logger.info(f"Unsubscribing user: chat_id={chat_id}")
        return self.user_repo.set_active(chat_id, active=False)

    def get_user(self, chat_id: int) -> Optional[User]:
        """
        Get a user by chat ID.

        Args:
            chat_id: Telegram chat ID

        Returns:
            User object or None if not found
        """
        return self.user_repo.get_user_by_chat_id(chat_id)

    def get_active_users(self) -> list:
        """
        Get all actively subscribed users.

        Returns:
            List of active User objects
        """
        return self.user_repo.get_active_users()

    def get_stats(self) -> dict:
        """
        Get user statistics.

        Returns:
            Dictionary with total, active, and inactive counts
        """
        return {
            'total': self.user_repo.get_total_count(),
            'active': self.user_repo.get_active_count(),
            'inactive': self.user_repo.get_inactive_count(),
        }