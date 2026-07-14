"""
Instagram scraper for the TN Startup Alert Bot.

Monitors organization Instagram profiles for event posts and announcements.
Uses a lightweight approach via public RSS bridge services since
the Instagram API requires complex OAuth.
"""

from datetime import datetime
from typing import List, Optional

import requests
from bs4 import BeautifulSoup

from bot.models.event import Event
from bot.scrapers.base_scraper import BaseScraper
from bot.scrapers.organizations import Organization
from bot.utils.logger import LoggerService
from bot.utils.parser import clean_text, parse_date

logger = LoggerService.get_logger(__name__)

# Public RSS bridge services that can convert Instagram to RSS
# These services don't require authentication
RSS_BRIDGE_SERVICES = [
    "https://rss-bridge.org/bridge01/?action=display&bridge=Instagram&url={profile}&format=Atom",
    "https://instasave.io/{profile}/rss",
]


class InstagramScraper(BaseScraper):
    """
    Scraper for monitoring Instagram profiles of organizations.

    Uses public RSS bridge services to fetch recent posts without
    requiring Instagram API authentication.
    """

    def __init__(self, organization: Organization, user_agent: Optional[str] = None):
        """
        Initialize the Instagram scraper for a specific organization.

        Args:
            organization: The Organization to monitor on Instagram
            user_agent: User agent string for HTTP requests
        """
        super().__init__(user_agent)
        self.organization = organization
        self.website_name = f"{organization.name} (Instagram)"

    def scrape(self, url: Optional[str] = None) -> List[Event]:
        """
        Fetch recent Instagram posts from the organization's profile.

        Args:
            url: Specific Instagram profile URL (optional)

        Returns:
            List of Event objects from Instagram
        """
        # Try to get the Instagram handle from the organization or URL
        instagram_handle = self._extract_handle(url)
        if not instagram_handle:
            logger.info(
                f"No Instagram handle for {self.organization.name}, skipping"
            )
            return []

        events: List[Event] = []

        # Try each RSS bridge service
        for bridge_template in RSS_BRIDGE_SERVICES:
            try:
                bridge_url = bridge_template.format(profile=instagram_handle)
                logger.debug(
                    f"Fetching Instagram posts for {instagram_handle} "
                    f"via {bridge_url}"
                )

                response = self.session.get(bridge_url, timeout=15)
                if response.status_code != 200:
                    continue

                # Try as RSS/Atom feed first
                soup = BeautifulSoup(response.text, 'lxml')
                entries = soup.select('entry, item')

                for entry in entries:
                    try:
                        event = self._parse_entry(entry, instagram_handle)
                        if event:
                            events.append(event)
                    except Exception as e:
                        logger.debug(f"Error parsing Instagram entry: {e}")
                        continue

                if events:
                    logger.info(
                        f"Found {len(events)} Instagram posts for "
                        f"{instagram_handle}"
                    )
                    break

            except Exception as e:
                logger.debug(f"RSS bridge failed for {instagram_handle}: {e}")
                continue

        # If RSS bridges failed, try direct Instagram page scraping
        if not events:
            try:
                profile_url = (
                    url or f"https://www.instagram.com/{instagram_handle}/"
                )
                events = self._scrape_direct(profile_url)
            except Exception as e:
                logger.debug(f"Direct Instagram scrape failed: {e}")

        return events

    def _extract_handle(self, url: Optional[str]) -> Optional[str]:
        """
        Extract the Instagram handle from a URL or organization data.

        Args:
            url: Instagram profile URL (optional)

        Returns:
            Instagram handle or None
        """
        if url and 'instagram.com' in url:
            # Extract handle from URL like https://www.instagram.com/handle/
            parts = url.rstrip('/').split('/')
            if parts:
                handle = parts[-1]
                if handle and handle != 'instagram.com':
                    return handle

        # Try organization's instagram field
        if self.organization.instagram and 'instagram.com' in self.organization.instagram:
            return self._extract_handle(self.organization.instagram)

        # Try to guess handle from organization name
        name_map = {
            'IEEE': 'ieeeorg',
            'ACM': 'acm_learn',
            'CSI': 'csi_india',
            'OWASP': 'owasp_foundation',
            'ASME': 'asmeorg',
            'SAE India': 'saeindia',
            'Google Developer Groups': 'gdg',
            'Microsoft Learn Student Ambassador': 'msstudentambassadors',
            'NASSCOM Future Skills': 'futureskillsprime',
            'Skill India Digital': 'skillindiadigital',
            'Data Science Association': 'datascienceassn',
            'ISRO Young Scientist (YUVIKA)': 'isro',
            'Institution of Engineers (India)': 'ieindia',
            'MSME Innovation Portal': 'msme_innovation',
            'ISTE': 'iste_org',
            'IETE': 'iete_org',
            'IAENG': 'iaeng_org',
        }
        return name_map.get(self.organization.name)

    def _parse_entry(
        self,
        entry,
        handle: str,
    ) -> Optional[Event]:
        """
        Parse an RSS/Atom entry into an Event.

        Args:
            entry: BeautifulSoup entry/item element
            handle: Instagram handle

        Returns:
            Event object or None
        """
        # Title
        title_el = entry.select_one('title')
        title = clean_text(title_el.get_text(strip=True)) if title_el else ""
        if not title:
            return None

        # Link
        link_el = entry.select_one('link[href], link')
        link = ""
        if link_el:
            link = link_el.get('href', '') or link_el.get_text(strip=True)
        if not link:
            link = f"https://www.instagram.com/p/"
            # Try to get shortcode from ID
            id_el = entry.select_one('id, guid')
            if id_el:
                link = f"https://www.instagram.com/p/{id_el.get_text(strip=True)[:11]}"

        # Description/content
        desc_el = entry.select_one(
            'summary, content, description, media:description'
        )
        description = clean_text(desc_el.get_text(strip=True)) if desc_el else ""
        # Truncate Instagram descriptions (they can be very long)
        if len(description) > 300:
            description = description[:300] + "..."

        # Date
        date_el = entry.select_one('published, updated, pubDate, dc:date')
        published_date = None
        if date_el:
            published_date = parse_date(date_el.get_text(strip=True))

        return Event(
            title=title[:100] if len(title) > 100 else title,
            description=description,
            website=self.website_name,
            url=link,
            published_date=published_date,
            category="Social Media",
        )

    def _extract_events(self, soup, base_url) -> List[Event]:
        """
        Required by BaseScraper - InstagramScraper uses its own scrape() method.

        This is a stub since InstagramScraper doesn't use the standard
        fetch-page-then-extract pattern. The scrape() method handles everything.

        Args:
            soup: Parsed HTML (unused)
            base_url: Base URL (unused)

        Returns:
            Empty list
        """
        return []

    def _scrape_direct(self, profile_url: str) -> List[Event]:
        """
        Scrape Instagram profile page directly as a fallback.

        Note: Instagram heavily restricts direct scraping, this is a
        best-effort approach that may not work reliably.

        Args:
            profile_url: Full Instagram profile URL

        Returns:
            List of Event objects
        """
        events: List[Event] = []
        try:
            # Instagram requires a specific user agent
            headers = {
                'User-Agent': (
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                    'AppleWebKit/537.36 (KHTML, like Gecko) '
                    'Chrome/120.0.0.0 Safari/537.36'
                ),
                'Accept-Language': 'en-US,en;q=0.9',
            }
            response = requests.get(profile_url, headers=headers, timeout=15)
            if response.status_code != 200:
                return []

            soup = BeautifulSoup(response.text, 'lxml')

            # Extract JSON data from script tags
            scripts = soup.select('script[type="application/json"]')
            for script in scripts:
                try:
                    import json
                    data = json.loads(script.get_text())
                    self._extract_from_json(data, events)
                except (json.JSONDecodeError, Exception):
                    continue

        except Exception as e:
            logger.debug(f"Direct Instagram scrape failed: {e}")

        return events

    def _extract_from_json(self, data: dict, events: List[Event]) -> None:
        """
        Recursively extract event data from Instagram JSON.

        Args:
            data: Parsed JSON data
            events: List to append extracted events to
        """
        if isinstance(data, dict):
            # Check if this node contains an Instagram post
            if data.get('__typename') in ('GraphImage', 'GraphVideo', 'GraphSidecar'):
                try:
                    node = data.get('node', data)
                    shortcode = node.get('shortcode', '')
                    caption = ""
                    caption_data = node.get('edge_media_to_caption', {}).get('edges', [])
                    if caption_data:
                        caption = caption_data[0].get('node', {}).get('text', '')

                    taken_at = node.get('taken_at_timestamp')
                    published_date = (
                        datetime.fromtimestamp(taken_at) if taken_at else None
                    )

                    events.append(Event(
                        title=caption[:80] + "..." if len(caption) > 80 else caption,
                        description=caption[:300] if caption else "",
                        website=self.website_name,
                        url=f"https://www.instagram.com/p/{shortcode}/",
                        published_date=published_date,
                        category="Social Media",
                    ))
                except Exception:
                    pass

            # Recurse into all values
            for value in data.values():
                if isinstance(value, (dict, list)):
                    self._extract_from_json(value, events)

        elif isinstance(data, list):
            for item in data:
                if isinstance(item, (dict, list)):
                    self._extract_from_json(item, events)