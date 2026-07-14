"""
Event data model for the TN Startup Alert Bot.

Represents a startup event scraped from monitored websites.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Event:
    """Represents a startup event from a monitored website."""

    title: str
    """Event title."""

    description: str
    """Event description text."""

    website: str
    """Source website name (StartupTN, TN Rise, Startup India)."""

    url: str
    """Direct URL to the event."""

    event_id: Optional[int] = None
    """Database record ID."""

    published_date: Optional[datetime] = None
    """When the event was published on the source website."""

    location: Optional[str] = None
    """Event location (if applicable)."""

    category: Optional[str] = None
    """Event category (e.g., Funding, Workshop, Hackathon)."""

    created_at: Optional[datetime] = None
    """When the event was first discovered by the bot."""

    hash_value: Optional[str] = None
    """Hash for duplicate detection."""

    def __post_init__(self) -> None:
        """Clean and validate data after initialization."""
        self.title = self.title.strip() if self.title else ''
        self.description = self.description.strip() if self.description else ''
        self.website = self.website.strip() if self.website else ''
        self.url = self.url.strip() if self.url else ''
        if self.location:
            self.location = self.location.strip()
        if self.category:
            self.category = self.category.strip()

    def to_dict(self) -> dict:
        """Convert to dictionary for database operations."""
        return {
            'title': self.title,
            'description': self.description,
            'website': self.website,
            'link': self.url,
            'published_date': self.published_date.isoformat() if self.published_date else None,
            'location': self.location,
            'category': self.category,
            'hash': self.hash_value,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Event':
        """Create Event from a database row dict."""
        published_date = data.get('published_date')
        if published_date and isinstance(published_date, str):
            try:
                published_date = datetime.fromisoformat(published_date)
            except ValueError:
                published_date = None

        created_at = data.get('created_at')
        if created_at and isinstance(created_at, str):
            try:
                created_at = datetime.fromisoformat(created_at)
            except ValueError:
                created_at = None

        return cls(
            title=data.get('title', ''),
            description=data.get('description', ''),
            website=data.get('website', ''),
            url=data.get('link', data.get('url', '')),
            event_id=data.get('id'),
            published_date=published_date,
            location=data.get('location'),
            category=data.get('category'),
            created_at=created_at,
            hash_value=data.get('hash'),
        )