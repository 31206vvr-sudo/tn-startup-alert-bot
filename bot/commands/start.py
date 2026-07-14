"""
/start command handler.

Subscribes the user and displays the welcome message.
"""

from datetime import datetime, timedelta, timezone

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.user_service import UserService
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)

WELCOME_MESSAGE = (
    "🚀 **Welcome to Tech Opportunity Alerts!**\n\n"
    "You'll receive instant notifications from **17 leading organizations**:\n\n"
    "🏢 **Professional Societies**\n"
    "IEEE • ACM • CSI • ISTE • IETE • IAENG\n\n"
    "🏢 **Tech Communities**\n"
    "GDG • OWASP • Microsoft Learn\n"
    "Data Science Association • ASME • SAE India\n\n"
    "🏢 **Government & Innovation**\n"
    "ISRO YUVIKA • Skill India Digital\n"
    "NASSCOM Future Skills • MSME Innovation\n"
    "Institution of Engineers (India)\n\n"
    "📱 **Social Media Monitoring**\n"
    "Instagram posts from all organizations are also tracked!\n\n"
    "Use /help anytime to see available commands."
)

REACTIVATED_MESSAGE = (
    "✅ **Welcome back!**\n\n"
    "Your notifications have been reactivated.\n"
    "You'll continue receiving event alerts."
)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle the /start command.

    Automatically subscribes the user and sends a welcome message.
    Automatically detects the user's chat ID from the update.

    Args:
        update: Telegram update object
        context: Telegram context object
    """
    user = update.effective_user
    chat_id = update.effective_chat.id

    if not user or not chat_id:
        logger.warning("Received /start with no user or chat_id")
        return

    # Get user service from context
    user_service: UserService = context.bot_data.get('user_service')
    if not user_service:
        logger.error("User service not available in context")
        await update.message.reply_text(
            "❌ Service unavailable. Please try again later."
        )
        return

    # Check if this user already existed before subscribing
    existing_user = user_service.get_user(chat_id)
    was_returning = existing_user is not None

    # Subscribe the user (auto-detects chat_id from update.effective_chat.id)
    subscribed_user = user_service.subscribe_user(
        chat_id=chat_id,
        username=user.username,
        first_name=user.first_name,
        language_code=user.language_code,
    )

    if was_returning:
        message = REACTIVATED_MESSAGE
    else:
        message = WELCOME_MESSAGE

    await update.message.reply_text(
        text=message,
        parse_mode='Markdown',
    )

    logger.info(
        f"User {chat_id} (@{user.username or 'no_username'}) "
        f"{'returned' if was_returning else 'joined'}"
    )