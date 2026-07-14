"""
/stop and /unsubscribe command handlers.

Disables notifications for the user.
"""

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.user_service import UserService
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle the /stop and /unsubscribe commands.

    Disables event notifications for the user.

    Args:
        update: Telegram update object
        context: Telegram context object
    """
    chat_id = update.effective_chat.id

    user_service: UserService = context.bot_data.get('user_service')
    if not user_service:
        await update.message.reply_text("❌ Service unavailable. Please try again later.")
        return

    success = user_service.unsubscribe_user(chat_id)
    if success:
        await update.message.reply_text(
            "🔕 **Notifications Disabled**\n\n"
            "You will no longer receive event alerts.\n\n"
            "To re-enable, use /subscribe or /start anytime.",
            parse_mode='Markdown',
        )
        logger.info(f"User {chat_id} unsubscribed")
    else:
        await update.message.reply_text(
            "❌ You're not currently subscribed.\n\n"
            "Use /start to subscribe and receive alerts.",
            parse_mode='Markdown',
        )


async def unsubscribe_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Alias for /stop command.

    Args:
        update: Telegram update object
        context: Telegram context object
    """
    await stop_command(update, context)