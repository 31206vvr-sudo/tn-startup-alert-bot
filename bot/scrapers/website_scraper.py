"""
Generic website scraper for monitoring events from organization websites.

This scraper can be used for any organization - it fetches their website
and looks for event-related content using common HTML patterns.
"""

from typing import List, Optional

from bs4 import BeautifulSoup

from bot.models.event import Event
from bot.scrapers.base_scraper import BaseScraper
from bot.scrapers.organizations import Organization
from bot.utils.logger import LoggerService
from bot.utils.parser import clean_text, parse_date

logger = LoggerService.get_logger(__name__)


class WebsiteScraper(BaseScraper):
    """
    Generic website scraper that can monitor any organization's website
    for events, announcements, and opportunities.
    """

    def __init__(self, organization: Organization, user_agent: Optional[str] = None):
        """
        Initialize the website scraper for a specific organization.

        Args:
            organization: The Organization to scrape
            user_agent: User agent string for HTTP requests
        """
        super().__init__(user_agent)
        self.organization = organization
        self.website_name = organization.name

    def scrape(self, url: Optional[str] = None) -> List[Event]:
        """
        Fetch and parse events from the organization's website.

        Tries common URL patterns:
        - /events
        - /news
        - /opportunities
        - The base website URL itself

        Args:
            url: Specific URL to scrape (optional, uses organization defaults)

        Returns:
            List of Event objects
        """
        all_events: List[Event] = []

        # URLs to try (in order of likelihood)
        urls_to_try = [
            url,
            f"{self.organization.website.rstrip('/')}/events",
            f"{self.organization.website.rstrip('/')}/event",
            f"{self.organization.website.rstrip('/')}/news",
            f"{self.organization.website.rstrip('/')}/announcements",
            f"{self.organization.website.rstrip('/')}/opportunities",
            f"{self.organization.website.rstrip('/')}/whats-new",
            f"{self.organization.website.rstrip('/')}/updates",
            self.organization.website,
        ]

        # Remove None and duplicates
        seen = set()
        unique_urls = []
        for u in urls_to_try:
            if u and u not in seen:
                seen.add(u)
                unique_urls.append(u)

        for target_url in unique_urls:
            try:
                html = self._fetch_page(target_url)
                soup = self._parse_html(html)
                events = self._extract_events(soup, target_url)

                if events:
                    logger.info(
                        f"Found {len(events)} events on {self.website_name} "
                        f"at {target_url}"
                    )
                    all_events.extend(events)
                    # If we found events, no need to try more URLs
                    break
                else:
                    logger.debug(
                        f"No events found on {self.website_name} at {target_url}"
                    )

            except Exception as e:
                logger.debug(
                    f"Failed to scrape {self.website_name} at {target_url}: {e}"
                )
                continue

        if not all_events:
            logger.info(f"No events found for {self.website_name}")

        return all_events

    def _extract_events(self, soup: BeautifulSoup, base_url: str) -> List[Event]:
        """
        Extract events from the page HTML using common event patterns.

        Looks for:
        - Event cards and list items
        - Articles with date information
        - Links with event-related text
        - Table rows with event data
        - Elements with event/date classes

        Args:
            soup: Parsed HTML
            base_url: Base URL for resolving links

        Returns:
            List of Event objects
        """
        events: List[Event] = []

        # Broad CSS selector to catch many common event layouts
        event_candidates = soup.select(
            '.event-item, .event-card, .card, article, '
            '.item, .list-item, .post-item, .news-item, '
            '.announcement-item, .opportunity-item, '
            '.events-list li, .news-list li, '
            '.event, .news, .post, '
            'tr.event-row, tr.news-row, '
            'div[class*="event"], div[class*="news"], '
            'div[class*="announcement"], div[class*="opportunity"], '
            'li[class*="event"], li[class*="news"], '
            '.elementor-post, .elementor-element, '
            '.blog-post, .post-card, .listing-item, '
            '.views-row, .node, .teaser, '
            '.field-content'
        )

        for element in event_candidates:
            try:
                event = self._extract_single_event(element, base_url)
                if event:
                    events.append(event)
            except Exception as e:
                logger.debug(f"Error extracting event element: {e}")
                continue

        # If broad selectors didn't find anything, try more generic patterns
        if not events:
            # Look for any heading + link combination that might be an event
            for heading in soup.select('h2, h3, h4, h5, strong'):
                parent = heading.parent
                if parent and parent.select_one('a[href]'):
                    event = self._extract_single_event(parent, base_url)
                    if event:
                        events.append(event)

        return events

    def _extract_single_event(
        self,
        element,
        base_url: str,
    ) -> Optional[Event]:
        """
        Extract a single event from an HTML element.

        Args:
            element: BeautifulSoup element
            base_url: Base URL for resolving links

        Returns:
            Event object or None
        """
        # Extract title
        title_el = element.select_one(
            'h2 a, h3 a, h4 a, h5 a, '
            '.title a, .event-title a, .heading a, '
            'h2, h3, h4, h5, '
            '.title, .event-title, .heading, '
            'a[href] strong, strong a'
        )
        if not title_el:
            return None

        title = title_el.get_text(strip=True)
        if not title or len(title) < 3:
            return None

        # Extract link - look for the best link
        link = ""
        link_el = element.select_one('a[href]')
        if link_el:
            href = link_el.get('href', '')
            if href.startswith('/'):
                # Resolve relative URL
                org_base = "/".join(base_url.split("/")[:3])  # https://domain.com
                link = f"{org_base}{href}"
            elif href.startswith('http'):
                link = href
            elif href.startswith('#'):
                link = base_url
            else:
                link = f"{base_url.rstrip('/')}/{href.lstrip('/')}"

        # Extract description
        desc_el = element.select_one(
            'p, .description, .event-description, '
            '.summary, .content, .text, '
            '.excerpt, .body, td'
        )
        description = clean_text(desc_el.get_text(strip=True)) if desc_el else ""

        # Extract date
        date_el = element.select_one(
            '.date, .event-date, time, '
            '.datetime, .published, .post-date, '
            '.event-meta, .meta, '
            '[datetime], .day, .month, .year, '
            '.date-display-single, .date-display-range, '
            'td:first-child, .field-date'
        )
        published_date = None
        if date_el:
            date_text = (
                date_el.get('datetime')
                or date_el.get('content')
                or date_el.get_text(strip=True)
            )
            published_date = parse_date(date_text)

        # Extract category/tag
        category_el = element.select_one(
            '.category, .event-category, .badge, '
            '.tag, .label, .type, .event-type, '
            '.term, .taxonomy, .field-category'
        )
        category = clean_text(category_el.get_text(strip=True)) if category_el else None

        # Extract location
        location_el = element.select_one(
            '.location, .event-location, .venue, '
            '.place, .address, .field-location'
        )
        location = clean_text(location_el.get_text(strip=True)) if location_el else None

        # Basic validation - skip items that don't look like events
        skip_keywords = [
            'login', 'register', 'sign in', 'sign up',
            'password', 'copyright', 'all rights reserved',
            'privacy', 'terms of', 'cookie',
        ]
        title_lower = title.lower()
        for keyword in skip_keywords:
            if keyword in title_lower:
                return None

        return Event(
            title=title,
            description=description,
            website=self.website_name,
            url=link,
            published_date=published_date,
            location=location,
            category=category,
        )