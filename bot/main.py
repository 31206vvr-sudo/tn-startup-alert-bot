"""
Main entry point for the TN Startup Alert Bot.

Initializes all services and starts the bot.
"""

from datetime import datetime

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from bot.config import Config
from bot.commands import (
    start_command,
    help_command,
    stop_command,
    subscribe_command,
    sources_command,
    status_command,
    stats_command,
    broadcast_command,
)
from bot.commands.stop import unsubscribe_command
from bot.database.database import DatabaseService
from bot.database.user_repository import UserRepository
from bot.database.event_repository import EventRepository
from bot.notifier.telegram_channel import TelegramNotificationChannel
from bot.scheduler.scheduler import SchedulerService
from bot.services.broadcast_service import BroadcastService
from bot.services.event_service import EventService
from bot.services.notification_service import NotificationService
from bot.services.scraper_service import ScraperService
from bot.services.user_service import UserService
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class BotApplication:
    """
    Main application class that wires together all components.

    Initializes services, registers handlers, and starts the bot.
    """

    def __init__(self):
        """Initialize the bot application."""
        self.config: Config = Config.load()
        self._setup_logging()

        # Database
        self.db = DatabaseService(self.config.database_path)

        # Repositories
        self.user_repo = UserRepository(self.db)
        self.event_repo = EventRepository(self.db)

        # Services
        self.user_service = UserService(self.user_repo)
        self.event_service = EventService(self.event_repo)

        # Notification
        self.notification_service = NotificationService()
        self.telegram_channel = TelegramNotificationChannel(
            self.config.telegram_bot_token
        )
        self.notification_service.register_channel('telegram', self.telegram_channel)

        # Broadcasting
        self.broadcast_service = BroadcastService(
            user_service=self.user_service,
            event_service=self.event_service,
            notification_service=self.notification_service,
        )

        # Scrapers - register all organizations
        self.scraper_service = ScraperService(self.config.user_agent)
        self._register_organization_scrapers()

        # Scheduler
        self.scheduler = SchedulerService(
            scraper_service=self.scraper_service,
            event_service=self.event_service,
            broadcast_service=self.broadcast_service,
            interval_minutes=self.config.check_interval_minutes,
            on_check_complete=self._on_check_complete,
        )

        # Telegram Application
        self.application: Application = (
            Application.builder()
            .token(self.config.telegram_bot_token)
            .build()
        )

        # Store services in bot_data for command handlers
        self._setup_bot_data()

        # Register handlers
        self._register_handlers()

        logger.info("Bot application initialized")

    def _setup_logging(self) -> None:
        """Configure logging from config."""
        LoggerService.configure_from_config(
            log_level=self.config.log_level,
            log_file=self.config.log_file,
        )

    def _register_organization_scrapers(self) -> None:
        """
        Register all organization scrapers (websites and Instagram).

        Creates WebsiteScraper for each of the 17 organizations.
        If SCRAPE_INSTAGRAM is enabled, also registers Instagram scrapers.
        """
        try:
            from bot.scrapers.organizations import ORGANIZATIONS
            from bot.scrapers.website_scraper import WebsiteScraper
            from bot.scrapers.instagram_scraper import InstagramScraper

            # Register website scraper for each organization
            for org in ORGANIZATIONS:
                self.scraper_service.register_scraper(
                    f"website_{org.name.lower().replace(' ', '_').replace('(', '').replace(')', '')}",
                    WebsiteScraper(org, self.config.user_agent),
                )

            logger.info(
                f"Registered {len(ORGANIZATIONS)} website scrapers"
            )

            # Register Instagram scrapers if enabled
            if self.config.scrape_instagram:
                instagram_count = 0
                for org in ORGANIZATIONS:
                    self.scraper_service.register_scraper(
                        f"instagram_{org.name.lower().replace(' ', '_').replace('(', '').replace(')', '')}",
                        InstagramScraper(org, self.config.user_agent),
                    )
                    instagram_count += 1

                logger.info(
                    f"Registered {instagram_count} Instagram scrapers"
                )

        except ImportError as e:
            logger.warning(f"Could not register organization scrapers: {e}")

    def _setup_bot_data(self) -> None:
        """Store services in bot_data for access by command handlers."""
        self.application.bot_data['config'] = self.config
        self.application.bot_data['db'] = self.db
        self.application.bot_data['user_service'] = self.user_service
        self.application.bot_data['event_service'] = self.event_service
        self.application.bot_data['broadcast_service'] = self.broadcast_service

    def _register_handlers(self) -> None:
        """Register all command handlers."""
        # User commands
        self.application.add_handler(CommandHandler("start", start_command))
        self.application.add_handler(CommandHandler("help", help_command))
        self.application.add_handler(CommandHandler("stop", stop_command))
        self.application.add_handler(
            CommandHandler("unsubscribe", unsubscribe_command)
        )
        self.application.add_handler(
            CommandHandler("subscribe", subscribe_command)
        )
        self.application.add_handler(CommandHandler("sources", sources_command))
        self.application.add_handler(CommandHandler("status", status_command))

        # Admin commands
        self.application.add_handler(CommandHandler("stats", stats_command))
        self.application.add_handler(
            CommandHandler("broadcast", broadcast_command)
        )

        # Error handler
        self.application.add_error_handler(self._error_handler)

    async def _error_handler(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Handle errors from the Telegram bot."""
        logger.error(f"Telegram error: {context.error}")

        # Notify admin if available
        if self.config.admin_ids and update:
            for admin_id in self.config.admin_ids:
                try:
                    await context.bot.send_message(
                        chat_id=admin_id,
                        text=f"❌ Bot Error: {context.error}",
                    )
                except Exception:
                    pass

    def _on_check_complete(
        self, total_found: int, new_saved: int
    ) -> None:
        """Callback when a check cycle completes."""
        now = datetime.utcnow().isoformat()
        self.db.set_setting('last_check', now)
        logger.info(
            f"Check cycle stored: {total_found} found, {new_saved} new"
        )

    def run(self) -> None:
        """
        Start the bot application.

        Initializes the scheduler and begins polling for Telegram updates.
        """
        logger.info("Starting TN Startup Alert Bot...")
        logger.info(f"Version: v{self.config.version}")
        logger.info(
            f"Admin IDs: {self.config.admin_ids or 'None configured'}"
        )
        logger.info(
            f"Monitoring {len(self.config.monitored_websites)} organizations"
        )

        # Start the scheduler in background
        self.scheduler.start()

        # Run the Telegram bot (blocking)
        try:
            logger.info("Bot is running. Press Ctrl+C to stop.")
            self.application.run_polling(allowed_updates=Update.ALL_TYPES)
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        finally:
            self.shutdown()

    def shutdown(self) -> None:
        """Gracefully shut down the bot."""
        logger.info("Shutting down...")
        self.scheduler.stop()
        self.db.close()
        logger.info("Shutdown complete")


def main() -> None:
    """Entry point for the bot application."""
    bot_app = BotApplication()
    bot_app.run()


if __name__ == "__main__":
    main()