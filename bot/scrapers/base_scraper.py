"""
Base scraper class for the TN Startup Alert Bot.

All website scrapers must inherit from this base class.
"""

from abc import ABC, abstractmethod
from typing import List, Optional

import requests
from bs4 import BeautifulSoup

from bot.models.event import Event
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class BaseScraper(ABC):
    """
    Base scraper class for extracting events from websites.

    Provides HTTP fetching, HTML parsing, and retry logic.
    Subclasses must implement _extract_events.
    """

    def __init__(self, user_agent: Optional[str] = None):
        """
        Initialize the base scraper.

        Args:
            user_agent: User agent string for HTTP requests
        """
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': self.user_agent})

    def _fetch_page(self, url: str, timeout: int = 30) -> str:
        """
        Fetch webpage content.

        Args:
            url: URL to fetch
            timeout: Request timeout in seconds

        Returns:
            HTML content as string

        Raises:
            requests.RequestException: If request fails
        """
        logger.info(f"Fetching page: {url}")
        response = self.session.get(url, timeout=timeout)
        response.raise_for_status()
        return response.text

    def _parse_html(self, html: str) -> BeautifulSoup:
        """
        Parse HTML content into BeautifulSoup object.

        Args:
            html: HTML string

        Returns:
            BeautifulSoup object
        """
        return BeautifulSoup(html, 'lxml')

    def scrape(self, url: str) -> List[Event]:
        """
        Main scraping method - fetch and parse events from a URL.

        Args:
            url: URL to scrape

        Returns:
            List of Event objects
        """
        events: List[Event] = []
        try:
            html = self._fetch_page(url)
            soup = self._parse_html(html)
            events = self._extract_events(soup, url)
            logger.info(f"Found {len(events)} events from {url}")
        except requests.RequestException as e:
            logger.error(f"Failed to fetch {url}: {e}")
        except Exception as e:
            logger.error(f"Unexpected error scraping {url}: {e}")
        return events

    @abstractmethod
    def _extract_events(self, soup: BeautifulSoup, base_url: str) -> List[Event]:
        """
        Extract events from parsed HTML.

        Args:
            soup: BeautifulSoup object of the page
            base_url: Base URL for resolving relative links

        Returns:
            List of Event objects
        """
        ...

    def close(self) -> None:
        """Close the HTTP session."""
        self.session.close()