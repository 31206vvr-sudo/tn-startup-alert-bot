"""
Configuration module for the TN Startup Alert Bot.

Loads all configuration from environment variables with sensible defaults.
"""

import os
from dataclasses import dataclass, field
from typing import List

from dotenv import load_dotenv

from bot.scrapers.organizations import get_organization_names
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)

# Load .env file from project root
_env_loaded = load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))


@dataclass
class Config:
    """Application configuration loaded from environment variables."""

    # Telegram
    telegram_bot_token: str = field(default_factory=lambda: os.getenv('TELEGRAM_BOT_TOKEN', ''))
    admin_ids: List[int] = field(default_factory=lambda: [
        int(x.strip()) for x in os.getenv('ADMIN_IDS', '').split(',') if x.strip()
    ])

    # Database
    database_path: str = field(default_factory=lambda: os.getenv('DATABASE_PATH', 'data/bot.db'))

    # Scheduler
    check_interval_minutes: int = field(
        default_factory=lambda: int(os.getenv('CHECK_INTERVAL', '15'))
    )

    # Scraping
    user_agent: str = field(default_factory=lambda: os.getenv(
        'USER_AGENT',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    ))

    # Instagram scraping (enable/disable)
    scrape_instagram: bool = field(
        default_factory=lambda: os.getenv('SCRAPE_INSTAGRAM', 'true').lower() == 'true'
    )

    # Logging
    log_level: str = field(default_factory=lambda: os.getenv('LOG_LEVEL', 'INFO'))
    log_file: str = field(default_factory=lambda: os.getenv('LOG_FILE', 'logs/bot.log'))

    # Organizations to monitor (from the organizations module)
    monitored_websites: List[str] = field(default_factory=get_organization_names)

    # Bot version
    version: str = "2.1.0"

    def __post_init__(self) -> None:
        """Validate configuration after initialization."""
        if not self.telegram_bot_token:
            raise ValueError(
                "TELEGRAM_BOT_TOKEN is not set! "
                "Please add it to your .env file."
            )

    @classmethod
    def load(cls) -> 'Config':
        """
        Load configuration from environment variables.

        Returns:
            Config instance with values from environment.
        """
        try:
            config = cls()
            if _env_loaded:
                logger.info("Configuration loaded from .env file")
            else:
                logger.info("Configuration loaded from environment variables")
            logger.info(f"Monitoring {len(config.monitored_websites)} organizations")
            return config
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            raise