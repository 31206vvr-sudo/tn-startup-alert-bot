import hashlib
from typing import Optional


def generate_event_hash(
    title: str,
    website: str,
    url: str
) -> str:
    """
    Generate a SHA256 hash for an event based on title, website, and URL.
    Used for duplicate detection.
    
    Args:
        title: Event title
        website: Source website name
        url: Event URL
    
    Returns:
        Hexadecimal hash string
    """
    # Normalize inputs
    title = title.strip().lower()
    website = website.strip().lower()
    url = url.strip().lower()
    
    # Create hash input
    hash_input = f"{title}|{website}|{url}"
    
    # Generate SHA256 hash
    return hashlib.sha256(hash_input.encode('utf-8')).hexdigest()


def verify_hash(
    title: str,
    website: str,
    url: str,
    expected_hash: str
) -> bool:
    """
    Verify if an event matches an expected hash.
    
    Args:
        title: Event title
        website: Source website name
        url: Event URL
        expected_hash: Expected hash value
    
    Returns:
        True if hashes match, False otherwise
    """
    return generate_event_hash(title, website, url) == expected_hash