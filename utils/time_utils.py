from datetime import datetime, timedelta
from typing import Optional
import pytz


def get_current_time(timezone: str = "Asia/Kolkata") -> datetime:
    """
    Get current time in specified timezone.
    
    Args:
        timezone: Timezone string (default: Asia/Kolkata for IST)
    
    Returns:
        Current datetime in specified timezone
    """
    try:
        tz = pytz.timezone(timezone)
        return datetime.now(tz)
    except pytz.exceptions.UnknownTimeZoneError:
        return datetime.now()


def format_datetime(dt: Optional[datetime], format_string: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format datetime object to string.
    
    Args:
        dt: Datetime object
        format_string: Output format string
    
    Returns:
        Formatted datetime string or empty string if dt is None
    """
    if not dt:
        return ""
    return dt.strftime(format_string)


def parse_datetime_string(
    date_string: str,
    formats: Optional[list[str]] = None
) -> Optional[datetime]:
    """
    Parse datetime string using multiple format attempts.
    
    Args:
        date_string: Date string to parse
        formats: List of format strings to try
    
    Returns:
        Parsed datetime or None if all formats fail
    """
    if not date_string:
        return None
    
    if formats is None:
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%B %d, %Y",
            "%d %B %Y",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M:%S.%f",
        ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt)
        except (ValueError, TypeError):
            continue
    
    return None


def is_recent(dt: Optional[datetime], hours: int = 24) -> bool:
    """
    Check if datetime is within recent hours.
    
    Args:
        dt: Datetime to check
        hours: Number of hours to consider recent
    
    Returns:
        True if datetime is recent, False otherwise
    """
    if not dt:
        return False
    
    # Make dt timezone-aware if it's naive
    if dt.tzinfo is None:
        dt = pytz.timezone("Asia/Kolkata").localize(dt)
    
    now = get_current_time()
    
    # Make now timezone-aware with same timezone as dt
    if now.tzinfo is None:
        now = pytz.timezone("Asia/Kolkata").localize(now)
    
    time_diff = now - dt
    return time_diff < timedelta(hours=hours)