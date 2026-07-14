"""
Logger service for the TN Startup Alert Bot.

Provides structured logging with console and file handlers.
"""

import logging
import sys
from pathlib import Path
from typing import Optional


class LoggerService:
    """Centralized logging service for the application."""

    _loggers: dict = {}

    @classmethod
    def get_logger(
        cls,
        name: str,
        log_level: str = "INFO",
        log_file: Optional[str] = None,
    ) -> logging.Logger:
        """
        Get or create a logger instance.

        Args:
            name: Logger name (typically __name__)
            log_level: Logging level string (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Optional path to log file

        Returns:
            Configured logger instance
        """
        if name in cls._loggers:
            return cls._loggers[name]

        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

        # Avoid adding duplicate handlers
        if not logger.handlers:
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S',
            )

            # Console handler
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

            # File handler (optional)
            if log_file:
                log_path = Path(log_file)
                log_path.parent.mkdir(parents=True, exist_ok=True)
                file_handler = logging.FileHandler(log_file, encoding='utf-8')
                file_handler.setLevel(logging.DEBUG)
                file_handler.setFormatter(formatter)
                logger.addHandler(file_handler)

        cls._loggers[name] = logger
        return logger

    @classmethod
    def configure_from_config(cls, log_level: str, log_file: Optional[str] = None) -> None:
        """
        Configure root logger from config values.

        Args:
            log_level: Logging level string
            log_file: Optional path to log file
        """
        root_logger = cls.get_logger('bot', log_level, log_file)
        root_logger.info(f"Logging configured at level: {log_level}")
        if log_file:
            root_logger.info(f"Log file: {log_file}")