"""
Comprehensive list of all monitored organizations with their websites
and social media links. Based on the provided Excel file.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Organization:
    """Represents an organization being monitored for events."""

    name: str
    """Full organization name."""

    website: str
    """Primary website URL."""

    priority: str = "High"
    """Priority level: High, Medium, Low."""

    instagram: Optional[str] = None
    """Instagram profile URL (optional)."""

    linkedin: Optional[str] = None
    """LinkedIn profile URL (optional)."""

    @property
    def display_name(self) -> str:
        """Get a shortened display name for the bot."""
        # Use the name as-is for display
        return self.name


# The 17 organizations from the Excel file
ORGANIZATIONS: List[Organization] = [
    Organization(
        name="IEEE",
        website="https://www.ieee.org/",
        priority="High",
    ),
    Organization(
        name="ACM",
        website="https://www.acm.org/",
        priority="High",
    ),
    Organization(
        name="CSI",
        website="https://csiindia.org/",
        priority="High",
    ),
    Organization(
        name="ISTE",
        website="https://iste.org/",
        priority="High",
    ),
    Organization(
        name="IETE",
        website="https://www.iete.org/",
        priority="High",
    ),
    Organization(
        name="IAENG",
        website="https://www.iaeng.org/",
        priority="High",
    ),
    Organization(
        name="Data Science Association",
        website="https://datascienceassn.org/",
        priority="High",
    ),
    Organization(
        name="Google Developer Groups",
        website="https://gdg.community.dev/",
        priority="High",
    ),
    Organization(
        name="Microsoft Learn Student Ambassador",
        website="https://mvp.microsoft.com/studentambassadors",
        priority="High",
    ),
    Organization(
        name="OWASP",
        website="https://owasp.org/",
        priority="High",
    ),
    Organization(
        name="NASSCOM Future Skills",
        website="https://www.futureskillsprime.in/",
        priority="High",
    ),
    Organization(
        name="Institution of Engineers (India)",
        website="https://www.ieindia.org/web/home",
        priority="High",
    ),
    Organization(
        name="ISRO Young Scientist (YUVIKA)",
        website="https://jigyasa.iirs.gov.in/yuvika",
        priority="High",
    ),
    Organization(
        name="Skill India Digital",
        website="https://www.skillindiadigital.gov.in/home",
        priority="High",
    ),
    Organization(
        name="SAE India",
        website="https://www.saeindia.org/",
        priority="High",
    ),
    Organization(
        name="ASME",
        website="https://www.asme.org/",
        priority="High",
    ),
    Organization(
        name="MSME Innovation Portal",
        website="https://innovative.msme.gov.in/",
        priority="High",
    ),
]


def get_organization(name: str) -> Optional[Organization]:
    """
    Get an organization by name (case-insensitive).

    Args:
        name: Organization name

    Returns:
        Organization or None if not found
    """
    name_lower = name.strip().lower()
    for org in ORGANIZATIONS:
        if org.name.lower() == name_lower:
            return org
        # Also match by short name
        if org.name.split("(")[0].strip().lower() == name_lower:
            return org
    return None


def get_high_priority() -> List[Organization]:
    """Get all high-priority organizations."""
    return [org for org in ORGANIZATIONS if org.priority == "High"]


def get_organization_names() -> List[str]:
    """Get list of all organization names."""
    return [org.name for org in ORGANIZATIONS]


def get_all_websites() -> List[str]:
    """Get list of all organization website URLs."""
    return [org.website for org in ORGANIZATIONS]