"""
Telegram notification channel for the TN Startup Alert Bot.

Implements the NotificationChannel interface for Telegram delivery.
Uses python-telegram-bot's application for sending messages.
"""

from typing import Optional

from telegram import Bot
from telegram.error import Forbidden, TelegramError

from bot.models.event import Event as EventModel
from bot.services.notification_service import NotificationChannel
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class TelegramNotificationChannel(NotificationChannel):
    """
    Telegram implementation of the NotificationChannel interface.

    Sends messages and event notifications via the Telegram Bot API.
    Handles error cases including blocked users and rate limiting.
    """

    def __init__(self, bot_token: str):
        """
        Initialize the Telegram notification channel.

        Args:
            bot_token: Telegram bot token
        """
        self.bot = Bot(token=bot_token)
        logger.info("Telegram notification channel initialized")

    def send_message(
        self,
        recipient_id: int,
        text: str,
        parse_mode: Optional[str] = 'Markdown',
    ) -> bool:
        """
        Send a text message to a Telegram user.

        Args:
            recipient_id: Telegram chat ID
            text: Message text
            parse_mode: Parse mode (Markdown, HTML, None)

        Returns:
            True if sent successfully, False otherwise

        Raises:
            Forbidden: If the user has blocked the bot
            TelegramError: For other Telegram API errors
        """
        try:
            self.bot.send_message(
                chat_id=recipient_id,
                text=text,
                parse_mode=parse_mode,
                disable_web_page_preview=False,
            )
            logger.debug(f"Message sent to {recipient_id}")
            return True

        except Forbidden as e:
            logger.warning(f"Bot blocked by user {recipient_id}")
            raise

        except TelegramError as e:
            logger.error(f"Telegram error sending to {recipient_id}: {e}")
            return False

        except Exception as e:
            logger.error(f"Unexpected error sending to {recipient_id}: {e}")
            return False

    def send_event(
        self,
        recipient_id: int,
        event: EventModel,
        formatted_message: str,
    ) -> bool:
        """
        Send an event notification to a Telegram user.

        Args:
            recipient_id: Telegram chat ID
            event: Event to notify about
            formatted_message: Pre-formatted event message

        Returns:
            True if sent successfully, False otherwise

        Raises:
            Forbidden: If the user has blocked the bot
            TelegramError: For other Telegram API errors
        """
        return self.send_message(
            recipient_id=recipient_id,
            text=formatted_message,
            parse_mode='Markdown',
        )

    def is_blocked_error(self, exception: Exception) -> bool:
        """
        Check if an exception indicates the user blocked the bot.

        Args:
            exception: Exception to check

        Returns:
            True if user blocked the bot
        """
        if isinstance(exception, Forbidden):
            error_msg = str(exception).lower()
            # Telegram returns 403 Forbidden when bot is blocked
            if 'forbidden' in error_msg or 'blocked' in error_msg:
                return True
        return False

    def send_typing(self, chat_id: int) -> None:
        """
        Send a typing indicator to a chat.

        Args:
            chat_id: Telegram chat ID
        """
        try:
            self.bot.send_chat_action(chat_id=chat_id, action='typing')
        except Exception as e:
            logger.debug(f"Failed to send typing indicator: {e}")