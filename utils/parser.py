import re
from datetime import datetime
from typing import Optional, List
from dateutil import parser as date_parser


def clean_text(text: Optional[str]) -> str:
    """
    Clean and normalize text content.
    
    Args:
        text: Raw text string
    
    Returns:
        Cleaned text string
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep emojis and basic punctuation
    text = re.sub(r'[^\w\s\-.,!?()#:/@\'\"°₹$%€£]', '', text)
    return text.strip()


def parse_date(date_string: Optional[str]) -> Optional[datetime]:
    """
    Parse date string to datetime object.
    
    Args:
        date_string: Date string in various formats
    
    Returns:
        Parsed datetime object or None if parsing fails
    """
    if not date_string:
        return None
    
    try:
        # Try parsing with dateutil
        return date_parser.parse(date_string, fuzzy=True)
    except (ValueError, TypeError):
        return None


def extract_urls(text: str) -> List[str]:
    """
    Extract URLs from text.
    
    Args:
        text: Text containing URLs
    
    Returns:
        List of extracted URLs
    """
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    return re.findall(url_pattern, text)


def truncate_text(text: str, max_length: int = 200) -> str:
    """
    Truncate text to specified length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
    
    Returns:
        Truncated text with ellipsis if needed
    """
    if len(text) <= max_length:
        return text
    return text[:max_length].rsplit(' ', 1)[0] + '...'


def normalize_event_title(title: str) -> str:
    """
    Normalize event title by removing extra spaces and special chars.
    
    Args:
        title: Raw event title
    
    Returns:
        Normalized title
    """
    if not title:
        return ""
    
    # Remove newlines and extra spaces
    title = ' '.join(title.split())
    # Remove common prefixes/suffixes
    title = re.sub(r'^(Event:\s*|New:\s*)', '', title, flags=re.IGNORECASE)
    return title.strip()