"""
Event service for the TN Startup Alert Bot.

Manages event data and notifications. This service is notification-channel-agnostic:
it knows nothing about Telegram, Discord, or any other delivery mechanism.
"""

from datetime import datetime
from typing import List, Optional

from bot.database.event_repository import EventRepository
from bot.models.event import Event as EventModel
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class EventService:
    """
    Service for event management operations.

    Handles event storage, retrieval, and notification preparation.
    Designed to be notification-channel agnostic - future channels like
    Discord, WhatsApp, Email can be plugged in without changing this service.
    """

    def __init__(self, event_repo: EventRepository):
        """
        Initialize the event service.

        Args:
            event_repo: Event repository instance
        """
        self.event_repo = event_repo

    def process_new_event(self, event: EventModel) -> Optional[EventModel]:
        """
        Process a newly scraped event.

        Saves to database if not a duplicate.

        Args:
            event: Event to process

        Returns:
            Saved Event if new, None if duplicate
        """
        saved = self.event_repo.save_event(event)
        if saved:
            logger.info(f"New event processed: {saved.title} ({saved.website})")
        else:
            logger.debug(f"Duplicate event skipped: {event.title}")
        return saved

    def get_events_by_website(self, website: str) -> List[EventModel]:
        """
        Get all events from a specific website.

        Args:
            website: Website name

        Returns:
            List of events
        """
        return self.event_repo.get_events_by_website(website)

    def get_recent_events(self, hours: int = 24) -> List[EventModel]:
        """
        Get events from the last N hours.

        Args:
            hours: Number of hours to look back

        Returns:
            List of recent events
        """
        return self.event_repo.get_recent_events(hours)

    def get_total_count(self) -> int:
        """
        Get total number of events processed.

        Returns:
            Total event count
        """
        return self.event_repo.get_total_count()

    def get_events_since(self, last_check: str) -> List[EventModel]:
        """
        Get events created since the last check timestamp.

        Args:
            last_check: ISO datetime string of last check

        Returns:
            List of new events since last check
        """
        return self.event_repo.get_new_events_since(last_check)

    def event_exists(self, title: str, website: str, url: str) -> bool:
        """
        Check if an event already exists.

        Args:
            title: Event title
            website: Source website
            url: Event URL

        Returns:
            True if event exists
        """
        return self.event_repo.event_exists(title, website, url)

    def format_event_message(self, event: EventModel) -> str:
        """
        Format an event as a human-readable notification message.

        This message format is channel-agnostic. Future channels can
        call this method or implement their own formatting.

        Args:
            event: Event to format

        Returns:
            Formatted message string
        """
        parts = ["🚀 **New Tech Opportunity Detected**\n"]

        # Website
        parts.append(f"🏢 **Website:**\n{event.website}\n")

        # Title
        parts.append(f"📢 **Event:**\n{event.title}\n")

        # Date
        if event.published_date:
            date_str = event.published_date.strftime('%d %B %Y')
            parts.append(f"📅 **Date:**\n{date_str}\n")

        # Location
        if event.location:
            parts.append(f"📍 **Location:**\n{event.location}\n")

        # Category
        if event.category:
            parts.append(f"🏷️ **Category:**\n{event.category}\n")

        # Description (truncated)
        if event.description:
            desc = event.description[:300]
            if len(event.description) > 300:
                desc += "..."
            parts.append(f"📝 **Description:**\n{desc}\n")

        # Link
        parts.append(f"🔗 **Apply Here:**\n{event.url}\n")

        # Separator
        parts.append("━━━━━━━━━━━━━━━━━━\n")

        # Hashtags
        hashtags = []
        if event.category:
            hashtag = f"#{event.category.replace(' ', '').replace('-', '')}"
            hashtags.append(hashtag)
        hashtags.append(f"#{event.website.replace(' ', '')}")

        parts.append(" ".join(hashtags))

        return "\n".join(parts)