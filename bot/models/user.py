"""
User data model for the TN Startup Alert Bot.

Represents a Telegram user subscribed to event notifications.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class User:
    """Represents a subscribed user of the bot."""

    chat_id: int
    """Telegram chat ID for this user."""

    username: Optional[str] = None
    """Telegram username (without @)."""

    first_name: Optional[str] = None
    """User's first name from Telegram."""

    language_code: Optional[str] = None
    """User's language code (e.g., 'en')."""

    user_id: Optional[int] = None
    """Database record ID."""

    is_active: bool = True
    """Whether the user is currently subscribed to notifications."""

    joined_at: Optional[datetime] = None
    """When the user first subscribed."""

    last_seen: Optional[datetime] = None
    """Last time the user interacted with the bot."""

    def __post_init__(self) -> None:
        """Initialize timestamps if not set."""
        now = datetime.utcnow()
        if self.joined_at is None:
            self.joined_at = now
        if self.last_seen is None:
            self.last_seen = now

    @property
    def is_subscribed(self) -> bool:
        """Check if user is actively subscribed."""
        return self.is_active

    @property
    def display_name(self) -> str:
        """Get the display name for this user."""
        if self.first_name:
            return self.first_name
        if self.username:
            return f"@{self.username}"
        return f"User {self.chat_id}"

    def to_dict(self) -> dict:
        """Convert to dictionary for database operations."""
        return {
            'chat_id': self.chat_id,
            'username': self.username,
            'first_name': self.first_name,
            'language_code': self.language_code,
            'is_active': 1 if self.is_active else 0,
            'joined_at': self.joined_at.isoformat() if self.joined_at else None,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'User':
        """Create User from a database row dict."""
        return cls(
            chat_id=data['chat_id'],
            username=data.get('username'),
            first_name=data.get('first_name'),
            language_code=data.get('language_code'),
            user_id=data.get('id'),
            is_active=bool(data.get('is_active', True)),
            joined_at=_parse_dt(data.get('joined_at')),
            last_seen=_parse_dt(data.get('last_seen')),
        )


def _parse_dt(value: Optional[str]) -> Optional[datetime]:
    """Parse an ISO datetime string, returning None on failure."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return None