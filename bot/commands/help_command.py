"""
/help command handler.

Displays all available commands to the user.
"""

from telegram import Update
from telegram.ext import ContextTypes

from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)

HELP_TEXT = (
    "🤖 **Tech Opportunity Alerts - Commands**\n\n"
    "📌 **Subscription**\n"
    "/start - Subscribe and see welcome message\n"
    "/subscribe - Enable notifications\n"
    "/stop - Disable notifications\n"
    "/unsubscribe - Alias of /stop\n\n"
    "ℹ️ **Information**\n"
    "/help - Show this help message\n"
    "/status - Show your subscription status\n"
    "/sources - Show monitored organizations\n\n"
    "🔔 **How it works**\n"
    "The bot monitors **17 organizations** including\n"
    "IEEE, ACM, CSI, GDG, OWASP, ISRO, MSME,\n"
    "NASSCOM, Skill India, and more.\n"
    "Also tracks Instagram posts!\n"
    "New opportunities are sent to you automatically.\n\n"
    "📱 **Monitored Sources**\n"
    "• Organization Websites (events/news)\n"
    "• Instagram Posts (social media alerts)\n\n"
    "💡 Need help? Contact the admin."
)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle the /help command.

    Displays all available commands.

    Args:
        update: Telegram update object
        context: Telegram context object
    """
    await update.message.reply_text(
        text=HELP_TEXT,
        parse_mode='Markdown',
    )
    logger.info(f"Help shown to user {update.effective_chat.id}")