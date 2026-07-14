"""
/subscribe command handler.

Re-enables notifications for a previously unsubscribed user.
"""

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.user_service import UserService
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


async def subscribe_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle the /subscribe command.

    Re-enables notifications for the user.

    Args:
        update: Telegram update object
        context: Telegram context object
    """
    user = update.effective_user
    chat_id = update.effective_chat.id

    user_service: UserService = context.bot_data.get('user_service')
    if not user_service:
        await update.message.reply_text("❌ Service unavailable. Please try again later.")
        return

    # Subscribe the user (upserts - creates or reactivates)
    subscribed_user = user_service.subscribe_user(
        chat_id=chat_id,
        username=user.username if user else None,
        first_name=user.first_name if user else None,
        language_code=user.language_code if user else None,
    )

    await update.message.reply_text(
        "✅ **Notifications Enabled**\n\n"
        "You are now subscribed to event alerts.\n"
        "You'll receive notifications about new startup opportunities.\n\n"
        "Use /stop anytime to disable.",
        parse_mode='Markdown',
    )

    logger.info(f"User {chat_id} subscribed via /subscribe")