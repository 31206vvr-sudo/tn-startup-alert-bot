"""
Scraper service for the TN Startup Alert Bot.

Manages all website scrapers and coordinates scraping operations.
"""

from typing import Dict, List, Optional

from bot.models.event import Event as EventModel
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class ScraperService:
    """
    Service for scraping events from monitored websites.

    Manages registered scrapers and runs them on schedule.
    """

    def __init__(self, user_agent: Optional[str] = None):
        """
        Initialize the scraper service.

        Args:
            user_agent: User agent string for HTTP requests
        """
        self._scrapers: Dict[str, object] = {}
        self.user_agent = user_agent

    def register_scraper(self, name: str, scraper: object) -> None:
        """
        Register a website scraper.

        Args:
            name: Scraper name (e.g., 'startuptn', 'tnrise')
            scraper: Scraper instance (must have a scrape(url) method)
        """
        self._scrapers[name] = scraper
        logger.info(f"Scraper registered: {name}")

    def get_scraper(self, name: str) -> Optional[object]:
        """
        Get a registered scraper by name.

        Args:
            name: Scraper name

        Returns:
            Scraper instance or None
        """
        return self._scrapers.get(name)

    def scrape_all(self) -> Dict[str, List[EventModel]]:
        """
        Run all registered scrapers.

        Returns:
            Dictionary mapping scraper names to lists of scraped events
        """
        results: Dict[str, List[EventModel]] = {}

        for name, scraper in self._scrapers.items():
            try:
                logger.info(f"Running scraper: {name}")
                # Each scraper has a scrape(url) method
                # We pass None or a default URL - scrapers that need specific
                # URLs should be self-contained
                events = scraper.scrape()
                results[name] = events
                logger.info(f"Scraper '{name}' found {len(events)} events")
            except Exception as e:
                logger.error(f"Scraper '{name}' failed: {e}")
                results[name] = []

        return results

    def scrape_website(self, name: str, url: str) -> List[EventModel]:
        """
        Run a specific scraper on a URL.

        Args:
            name: Scraper name
            url: URL to scrape

        Returns:
            List of scraped events
        """
        scraper = self.get_scraper(name)
        if not scraper:
            logger.warning(f"Scraper '{name}' not found")
            return []

        try:
            logger.info(f"Scraping {name} at {url}")
            events = scraper.scrape(url)
            logger.info(f"Found {len(events)} events from {name}")
            return events
        except Exception as e:
            logger.error(f"Failed to scrape {name}: {e}")
            return []