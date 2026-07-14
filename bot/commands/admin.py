"""
Admin command handlers for the TN Startup Alert Bot.

Restricted to users listed in ADMIN_IDS environment variable.
"""

import os
from datetime import datetime

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.broadcast_service import BroadcastService
from bot.services.event_service import EventService
from bot.services.user_service import UserService
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


def _is_admin(update: Update, config) -> bool:
    """
    Check if the user is an admin.

    Args:
        update: Telegram update object
        config: Bot configuration

    Returns:
        True if user is an admin
    """
    if not config or not config.admin_ids:
        return False
    user_id = update.effective_user.id
    return user_id in config.admin_ids


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle the /stats command (admin only).

    Shows total users, active users, inactive users, events sent,
    database size, and last check time.

    Args:
        update: Telegram update object
        context: Telegram context object
    """
    config = context.bot_data.get('config')

    if not _is_admin(update, config):
        await update.message.reply_text("⛔ This command is for admins only.")
        return

    user_service: UserService = context.bot_data.get('user_service')
    event_service: EventService = context.bot_data.get('event_service')
    db = context.bot_data.get('db')

    if not user_service or not event_service:
        await update.message.reply_text("❌ Service unavailable.")
        return

    # Gather statistics
    user_stats = user_service.get_stats()
    event_count = event_service.get_total_count()

    # Database size
    db_size_bytes = db.get_database_size() if db else 0
    db_size_mb = db_size_bytes / (1024 * 1024)

    # Last check time
    last_check = db.get_setting('last_check', 'Never') if db else 'Never'

    message = (
        "📊 **Bot Statistics**\n\n"
        f"👥 **Total Users:** {user_stats['total']}\n"
        f"✅ **Active Users:** {user_stats['active']}\n"
        f"❌ **Inactive Users:** {user_stats['inactive']}\n"
        f"📦 **Events Found:** {event_count}\n"
        f"💾 **Database Size:** {db_size_mb:.2f} MB\n"
        f"🕐 **Last Check:** {last_check}\n"
        f"📌 **Version:** v{config.version if config else '2.0.0'}\n"
        f"🆔 **Admin ID:** {update.effective_user.id}"
    )

    await update.message.reply_text(
        text=message,
        parse_mode='Markdown',
    )
    logger.info(f"Stats viewed by admin {update.effective_user.id}")


async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle the /broadcast command (admin only).

    Sends a manual message to all subscribed users.
    Usage: /broadcast Your message here

    Args:
        update: Telegram update object
        context: Telegram context object
    """
    config = context.bot_data.get('config')

    if not _is_admin(update, config):
        await update.message.reply_text("⛔ This command is for admins only.")
        return

    # Get the message text after the command
    args = context.args
    if not args:
        await update.message.reply_text(
            "📢 **Usage:** /broadcast Your message here\n\n"
            "Sends a message to all active subscribers.",
            parse_mode='Markdown',
        )
        return

    message_text = ' '.join(args)

    broadcast_service: BroadcastService = context.bot_data.get('broadcast_service')
    if not broadcast_service:
        await update.message.reply_text("❌ Broadcast service unavailable.")
        return

    # Confirm with admin
    await update.message.reply_text(
        "📤 **Broadcasting message to all users...**\n\n"
        f"Message: {message_text[:100]}{'...' if len(message_text) > 100 else ''}",
        parse_mode='Markdown',
    )

    # Execute broadcast
    result = broadcast_service.broadcast_message(
        message=message_text,
        channel_name='telegram',
        parse_mode='Markdown',
    )

    # Send result
    await update.message.reply_text(
        f"✅ **Broadcast Complete**\n\n"
        f"📤 **Sent:** {result.success_count}\n"
        f"❌ **Failed:** {result.failed_count}\n"
        f"🚫 **Blocked:** {result.blocked_count}\n"
        f"👥 **Total:** {result.total_users}",
        parse_mode='Markdown',
    )

    logger.info(
        f"Admin broadcast by {update.effective_user.id}: "
        f"{result.success_count}/{result.total_users} sent"
    )