"""
/status command handler.

Shows the user's subscription status and bot information.
"""

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.user_service import UserService
from bot.services.event_service import EventService
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle the /status command.

    Shows subscription status, join date, monitored websites count,
    and bot version.

    Args:
        update: Telegram update object
        context: Telegram context object
    """
    chat_id = update.effective_chat.id

    user_service: UserService = context.bot_data.get('user_service')
    event_service: EventService = context.bot_data.get('event_service')
    config = context.bot_data.get('config')

    if not user_service:
        await update.message.reply_text("❌ Service unavailable.")
        return

    user = user_service.get_user(chat_id)
    if not user:
        await update.message.reply_text(
            "❌ You are not registered.\n\n"
            "Use /start to subscribe.",
            parse_mode='Markdown',
        )
        return

    # Build status message
    status_icon = "✅ Active" if user.is_active else "❌ Inactive"
    join_date = user.joined_at.strftime('%d %B %Y') if user.joined_at else 'N/A'
    website_count = len(config.monitored_websites) if config else 3
    bot_version = config.version if config else "2.0.0"
    total_events = event_service.get_total_count() if event_service else 0

    message = (
        f"📊 **Your Status**\n\n"
        f"👤 **User:** {user.display_name}\n"
        f"🆔 **Chat ID:** `{chat_id}`\n"
        f"🔔 **Subscription:** {status_icon}\n"
        f"📅 **Joined:** {join_date}\n\n"
        f"**Bot Information**\n"
        f"🌐 **Websites Monitored:** {website_count}\n"
        f"📦 **Total Events Found:** {total_events}\n"
        f"📌 **Version:** v{bot_version}\n\n"
        f"Use /help to see all commands."
    )

    await update.message.reply_text(
        text=message,
        parse_mode='Markdown',
    )
    logger.debug(f"Status shown to user {chat_id}")