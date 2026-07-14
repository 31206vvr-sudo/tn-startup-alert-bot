"""
Notification service for the TN Startup Alert Bot.

Abstract interface for notification delivery channels.
Concrete implementations (Telegram, Discord, WhatsApp, etc.)
extend this base class.

This is the plugin point for future notification channels.
"""

from abc import ABC, abstractmethod
from typing import Optional

from bot.models.event import Event as EventModel
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class NotificationChannel(ABC):
    """
    Abstract base class for notification delivery channels.

    All notification channels must implement:
    - send_message: Send a text message to a recipient
    - send_event: Send a formatted event notification
    """

    @abstractmethod
    def send_message(
        self,
        recipient_id: int,
        text: str,
        parse_mode: Optional[str] = None,
    ) -> bool:
        """
        Send a plain text message to a recipient.

        Args:
            recipient_id: Channel-specific recipient identifier
            text: Message text to send
            parse_mode: Optional parse mode (e.g., Markdown, HTML)

        Returns:
            True if sent successfully, False otherwise
        """
        ...

    @abstractmethod
    def send_event(
        self,
        recipient_id: int,
        event: EventModel,
        formatted_message: str,
    ) -> bool:
        """
        Send an event notification to a recipient.

        Args:
            recipient_id: Channel-specific recipient identifier
            event: Event to notify about
            formatted_message: Pre-formatted event message

        Returns:
            True if sent successfully, False otherwise
        """
        ...

    @abstractmethod
    def is_blocked_error(self, exception: Exception) -> bool:
        """
        Check if an exception indicates the user has blocked the bot.

        Args:
            exception: The exception to check

        Returns:
            True if the error indicates blocked by user
        """
        ...


class NotificationService:
    """
    Notification service that manages all delivery channels.

    Currently supports Telegram. Can be extended to support
    Discord, WhatsApp, Email, Push Notifications, etc.
    """

    def __init__(self):
        """Initialize notification service."""
        self._channels: dict[str, NotificationChannel] = {}

    def register_channel(self, name: str, channel: NotificationChannel) -> None:
        """
        Register a notification delivery channel.

        Args:
            name: Channel name (e.g., 'telegram', 'discord')
            channel: Channel implementation
        """
        self._channels[name] = channel
        logger.info(f"Notification channel registered: {name}")

    def get_channel(self, name: str) -> Optional[NotificationChannel]:
        """
        Get a registered notification channel.

        Args:
            name: Channel name

        Returns:
            Channel implementation or None
        """
        return self._channels.get(name)

    def send_to_user(
        self,
        channel_name: str,
        user_id: int,
        message: str,
        parse_mode: Optional[str] = None,
    ) -> bool:
        """
        Send a message to a user via a specific channel.

        Args:
            channel_name: Channel to use
            user_id: Recipient user identifier
            message: Message text
            parse_mode: Optional parse mode

        Returns:
            True if sent successfully
        """
        channel = self.get_channel(channel_name)
        if not channel:
            logger.warning(f"Channel '{channel_name}' not registered")
            return False
        return channel.send_message(user_id, message, parse_mode)

    def send_event_to_user(
        self,
        channel_name: str,
        user_id: int,
        event: EventModel,
        formatted_message: str,
    ) -> bool:
        """
        Send an event notification to a user via a specific channel.

        Args:
            channel_name: Channel to use
            user_id: Recipient user identifier
            event: Event to notify about
            formatted_message: Pre-formatted event message

        Returns:
            True if sent successfully
        """
        channel = self.get_channel(channel_name)
        if not channel:
            logger.warning(f"Channel '{channel_name}' not registered")
            return False
        return channel.send_event(user_id, event, formatted_message)

    def is_blocked_error(self, channel_name: str, exception: Exception) -> bool:
        """
        Check if an error indicates the user has blocked the bot.

        Args:
            channel_name: Channel name
            exception: Exception to check

        Returns:
            True if blocked by user
        """
        channel = self.get_channel(channel_name)
        if not channel:
            return False
        return channel.is_blocked_error(exception)