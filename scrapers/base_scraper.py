from abc import ABC, abstractmethod
from typing import List, Optional
import requests
from bs4 import BeautifulSoup

from models.event import Event
from utils.logger import logger
from utils.retry import retry, RetryableHTTPError, NonRetryableHTTPError
from utils.parser import clean_text, parse_date


class BaseScraper(ABC):
    """Base scraper class that all website scrapers must inherit from."""
    
    def __init__(self, user_agent: str = None):
        """
        Initialize base scraper.
        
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
    
    @retry(max_attempts=3, delay=1.0, backoff=2.0, exceptions=(requests.RequestException,))
    def _fetch_page(self, url: str, timeout: int = 30) -> str:
        """
        Fetch webpage content with retry logic.
        
        Args:
            url: URL to fetch
            timeout: Request timeout in seconds
        
        Returns:
            HTML content as string
        
        Raises:
            RetryableHTTPError: If request fails after retries
        """
        logger.info(f"Fetching page: {url}")
        
        response = self.session.get(url, timeout=timeout)
        response.raise_for_status()
        
        return response.text
    
    def _parse_html(self, html: str) -> BeautifulSoup:
        """
        Parse HTML content.
        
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
        events = []
        
        try:
            html = self._fetch_page(url)
            soup = self._parse_html(html)
            events = self._extract_events(soup, url)
            
            logger.info(f"Found {len(events)} events from {url}")
            return events
            
        except RetryableHTTPError as e:
            logger.error(f"Failed to fetch {url} after retries: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error scraping {url}: {str(e)}")
            return []
    
    @abstractmethod
    def _extract_events(self, soup: BeautifulSoup, base_url: str) -> List[Event]:
        """
        Extract events from parsed HTML. Must be implemented by subclasses.
        
        Args:
            soup: BeautifulSoup object of the page
            base_url: Base URL for resolving relative links
        
        Returns:
            List of Event objects
        """
        pass
    
    def close(self):
        """Close session."""
        self.session.close()