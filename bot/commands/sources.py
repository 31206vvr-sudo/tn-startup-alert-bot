"""
/sources command handler.

Shows the monitored websites to the user.
"""

from telegram import Update
from telegram.ext import ContextTypes

from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)

SOURCES_MESSAGE = (
    "🌐 **Monitored Organizations**\n\n"
    "The bot monitors **17 organizations** across two channels:\n\n"
    "🏢 **Professional Societies (Websites + Instagram)**\n"
    "1. IEEE\n"
    "2. ACM\n"
    "3. CSI (Computer Society of India)\n"
    "4. ISTE\n"
    "5. IETE\n"
    "6. IAENG\n\n"
    "🏢 **Tech Communities (Websites + Instagram)**\n"
    "7. Google Developer Groups (GDG)\n"
    "8. Microsoft Learn Student Ambassador\n"
    "9. OWASP\n"
    "10. Data Science Association\n"
    "11. ASME\n"
    "12. SAE India\n\n"
    "🏢 **Government & Innovation (Websites + Instagram)**\n"
    "13. NASSCOM Future Skills\n"
    "14. Institution of Engineers (India)\n"
    "15. ISRO Young Scientist Program (YUVIKA)\n"
    "16. Skill India Digital\n"
    "17. MSME Innovation Portal\n\n"
    "📱 **Instagram** — Posts from all organizations (where available)\n"
    "🔁 Check interval: Every 15 minutes"
)


async def sources_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle the /sources command.

    Shows monitored websites to the user.

    Args:
        update: Telegram update object
        context: Telegram context object
    """
    await update.message.reply_text(
        text=SOURCES_MESSAGE,
        parse_mode='Markdown',
    )
    logger.debug(f"Sources shown to user {update.effective_chat.id}")