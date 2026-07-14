"""
Broadcast service for the TN Startup Alert Bot.

Handles broadcasting events to all subscribed users across all channels.
"""

from datetime import datetime
from typing import List

from bot.models.event import Event as EventModel
from bot.models.user import User
from bot.services.event_service import EventService
from bot.services.notification_service import NotificationService
from bot.services.user_service import UserService
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class BroadcastResult:
    """Result of a broadcast operation."""

    def __init__(
        self,
        event_title: str,
        total_users: int = 0,
        success_count: int = 0,
        failed_count: int = 0,
        blocked_count: int = 0,
    ):
        """
        Initialize broadcast result.

        Args:
            event_title: Title of the event broadcast
            total_users: Total users targeted
            success_count: Successful deliveries
            failed_count: Failed deliveries
            blocked_count: Users who blocked the bot
        """
        self.event_title = event_title
        self.total_users = total_users
        self.success_count = success_count
        self.failed_count = failed_count
        self.blocked_count = blocked_count
        self.timestamp = datetime.utcnow()

    @property
    def is_complete(self) -> bool:
        """Check if all deliveries were attempted."""
        return self.total_users == (self.success_count + self.failed_count + self.blocked_count)

    def __str__(self) -> str:
        """String representation of broadcast result."""
        return (
            f"Broadcast '{self.event_title}': "
            f"{self.success_count}/{self.total_users} sent, "
            f"{self.failed_count} failed, "
            f"{self.blocked_count} blocked"
        )


class BroadcastService:
    """
    Service for broadcasting events to all subscribed users.

    Iterates over all active users and sends event notifications
    through the registered notification channels.
    """

    def __init__(
        self,
        user_service: UserService,
        event_service: EventService,
        notification_service: NotificationService,
    ):
        """
        Initialize the broadcast service.

        Args:
            user_service: User service instance
            event_service: Event service instance
            notification_service: Notification service instance
        """
        self.user_service = user_service
        self.event_service = event_service
        self.notification_service = notification_service

    def broadcast_event(
        self,
        event: EventModel,
        channel_name: str = 'telegram',
    ) -> BroadcastResult:
        """
        Broadcast an event to all active users.

        Args:
            event: Event to broadcast
            channel_name: Notification channel to use

        Returns:
            BroadcastResult with delivery statistics
        """
        logger.info(f"Starting broadcast for event: {event.title}")

        # Get all active users
        active_users: List[User] = self.user_service.get_active_users()
        total_users = len(active_users)

        if total_users == 0:
            logger.info("No active users to broadcast to")
            return BroadcastResult(event.title)

        # Format the message once for all users
        formatted_message = self.event_service.format_event_message(event)

        result = BroadcastResult(event.title, total_users=total_users)

        for user in active_users:
            try:
                success = self.notification_service.send_event_to_user(
                    channel_name=channel_name,
                    user_id=user.chat_id,
                    event=event,
                    formatted_message=formatted_message,
                )

                if success:
                    result.success_count += 1
                else:
                    result.failed_count += 1
                    logger.warning(f"Failed to send to user {user.chat_id}")

            except Exception as e:
                # Check if user blocked the bot
                if self.notification_service.is_blocked_error(channel_name, e):
                    # Mark user as inactive
                    self.user_service.unsubscribe_user(user.chat_id)
                    result.blocked_count += 1
                    logger.info(
                        f"User {user.chat_id} blocked the bot. "
                        f"Marked as inactive."
                    )
                else:
                    result.failed_count += 1
                    logger.error(
                        f"Error sending to user {user.chat_id}: {e}"
                    )

        logger.info(f"Broadcast completed: {result}")
        return result

    def broadcast_message(
        self,
        message: str,
        channel_name: str = 'telegram',
        parse_mode: str = 'Markdown',
    ) -> BroadcastResult:
        """
        Broadcast a plain text message to all active users.

        Args:
            message: Message text to broadcast
            channel_name: Notification channel to use
            parse_mode: Parse mode for the message

        Returns:
            BroadcastResult with delivery statistics
        """
        logger.info("Starting message broadcast")

        active_users: List[User] = self.user_service.get_active_users()
        total_users = len(active_users)

        if total_users == 0:
            logger.info("No active users to broadcast to")
            return BroadcastResult("Message Broadcast")

        result = BroadcastResult("Message Broadcast", total_users=total_users)

        for user in active_users:
            try:
                success = self.notification_service.send_to_user(
                    channel_name=channel_name,
                    user_id=user.chat_id,
                    message=message,
                    parse_mode=parse_mode,
                )

                if success:
                    result.success_count += 1
                else:
                    result.failed_count += 1

            except Exception as e:
                if self.notification_service.is_blocked_error(channel_name, e):
                    self.user_service.unsubscribe_user(user.chat_id)
                    result.blocked_count += 1
                else:
                    result.failed_count += 1
                    logger.error(f"Error broadcasting to user {user.chat_id}: {e}")

        logger.info(f"Message broadcast completed: {result}")
        return result