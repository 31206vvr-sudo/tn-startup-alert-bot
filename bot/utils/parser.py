"""
Parser utilities for the TN Startup Alert Bot.

Provides text cleaning and date parsing functions used by scrapers.
"""

import re
from datetime import datetime
from typing import Optional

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
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s\-.,!?()#:/@\'\"°₹$%€£]', '', text)
    return text.strip()


def parse_date(date_string: Optional[str]) -> Optional[datetime]:
    """
    Parse a date string into a datetime object.

    Args:
        date_string: Date string in various formats

    Returns:
        Parsed datetime or None if parsing fails
    """
    if not date_string:
        return None
    try:
        return date_parser.parse(date_string, fuzzy=True)
    except (ValueError, TypeError):
        return None


def extract_urls(text: str) -> list:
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
    Truncate text to a maximum length.

    Args:
        text: Text to truncate
        max_length: Maximum character length

    Returns:
        Truncated text with ellipsis if needed
    """
    if len(text) <= max_length:
        return text
    return text[:max_length].rsplit(' ', 1)[0] + '...'