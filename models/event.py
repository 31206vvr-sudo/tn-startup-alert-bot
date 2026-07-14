from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Event:
    """Event data model representing a startup opportunity."""
    
    title: str
    description: str
    website: str
    url: str
    published_date: Optional[datetime] = None
    location: Optional[str] = None
    category: Optional[str] = None
    
    def __post_init__(self):
        """Validate and clean data after initialization."""
        self.title = self.title.strip()
        self.description = self.description.strip()
        self.website = self.website.strip()
        self.url = self.url.strip()
        if self.location:
            self.location = self.location.strip()
        if self.category:
            self.category = self.category.strip()
    
    def to_dict(self) -> dict:
        """
        Convert event to dictionary.
        
        Returns:
            Dictionary representation of event
        """
        return {
            'title': self.title,
            'description': self.description,
            'website': self.website,
            'url': self.url,
            'published_date': self.published_date.isoformat() if self.published_date else None,
            'location': self.location,
            'category': self.category,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Event':
        """
        Create Event from dictionary.
        
        Args:
            data: Dictionary containing event data
        
        Returns:
            Event instance
        """
        published_date = data.get('published_date')
        if published_date and isinstance(published_date, str):
            try:
                published_date = datetime.fromisoformat(published_date)
            except ValueError:
                published_date = None
        
        return cls(
            title=data.get('title', ''),
            description=data.get('description', ''),
            website=data.get('website', ''),
            url=data.get('url', ''),
            published_date=published_date,
            location=data.get('location'),
            category=data.get('category'),
        )