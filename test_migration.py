"""
Test script to verify database migration, all imports, and new organization scrapers.
Run with: python test_migration.py
"""

import sys
import os

# Ensure the project root is in the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_imports():
    """Test all imports resolve correctly."""
    print("Testing imports...")

    from bot.config import Config
    print("  ✅ bot.config.Config")

    from bot.models.user import User
    print("  ✅ bot.models.user.User")

    from bot.models.event import Event
    print("  ✅ bot.models.event.Event")

    from bot.utils.logger import LoggerService
    print("  ✅ bot.utils.logger.LoggerService")

    from bot.utils.parser import parse_date, clean_text
    print("  ✅ bot.utils.parser")

    from bot.database.database import DatabaseService
    print("  ✅ bot.database.database.DatabaseService")

    from bot.database.user_repository import UserRepository
    print("  ✅ bot.database.user_repository.UserRepository")

    from bot.database.event_repository import EventRepository
    print("  ✅ bot.database.event_repository.EventRepository")

    from bot.services.user_service import UserService
    print("  ✅ bot.services.user_service.UserService")

    from bot.services.event_service import EventService
    print("  ✅ bot.services.event_service.EventService")

    from bot.services.notification_service import NotificationService, NotificationChannel
    print("  ✅ bot.services.notification_service")

    from bot.services.broadcast_service import BroadcastService, BroadcastResult
    print("  ✅ bot.services.broadcast_service")

    from bot.services.scraper_service import ScraperService
    print("  ✅ bot.services.scraper_service")

    from bot.notifier.telegram_channel import TelegramNotificationChannel
    print("  ✅ bot.notifier.telegram_channel.TelegramNotificationChannel")

    from bot.scheduler.scheduler import SchedulerService
    print("  ✅ bot.scheduler.scheduler.SchedulerService")

    # New scraper modules
    from bot.scrapers.base_scraper import BaseScraper
    print("  ✅ bot.scrapers.base_scraper.BaseScraper")

    from bot.scrapers.website_scraper import WebsiteScraper
    print("  ✅ bot.scrapers.website_scraper.WebsiteScraper")

    from bot.scrapers.instagram_scraper import InstagramScraper
    print("  ✅ bot.scrapers.instagram_scraper.InstagramScraper")

    from bot.scrapers.organizations import (
        Organization, ORGANIZATIONS,
        get_organization_names, get_all_websites,
    )
    print("  ✅ bot.scrapers.organizations")

    # New command imports
    from bot.commands.start import start_command
    print("  ✅ bot.commands.start")

    from bot.commands.help_command import help_command
    print("  ✅ bot.commands.help_command")

    from bot.commands.stop import stop_command, unsubscribe_command
    print("  ✅ bot.commands.stop")

    from bot.commands.subscribe import subscribe_command
    print("  ✅ bot.commands.subscribe")

    from bot.commands.sources import sources_command
    print("  ✅ bot.commands.sources")

    from bot.commands.status import status_command
    print("  ✅ bot.commands.status")

    from bot.commands.admin import stats_command, broadcast_command
    print("  ✅ bot.commands.admin")

    print("\n✅ All imports successful!")


def test_organizations():
    """Test the organizations data."""
    print("\nTesting organizations module...")

    from bot.scrapers.organizations import ORGANIZATIONS, get_organization_names, get_all_websites

    # Verify 17 organizations
    assert len(ORGANIZATIONS) == 17, f"Expected 17, got {len(ORGANIZATIONS)}"
    print(f"  ✅ {len(ORGANIZATIONS)} organizations defined")

    names = get_organization_names()
    assert len(names) == 17
    print(f"  ✅ Organization names: {len(names)}")

    # Verify all have websites
    websites = get_all_websites()
    for i, ws in enumerate(websites):
        assert ws.startswith('http'), f"Org {i}: {ws} doesn't start with http"
    print(f"  ✅ All {len(websites)} organizations have valid website URLs")

    # Verify specific organizations exist
    org_names = [o.name for o in ORGANIZATIONS]
    expected = ['IEEE', 'ACM', 'CSI', 'OWASP', 'ISRO Young Scientist (YUVIKA)']
    for name in expected:
        assert name in org_names, f"Missing: {name}"
    print(f"  ✅ Key organizations present: IEEE, ACM, CSI, OWASP, ISRO YUVIKA")

    print("✅ Organizations module test passed!")


def test_website_scraper():
    """Test the WebsiteScraper can be instantiated."""
    print("\nTesting WebsiteScraper...")

    from bot.scrapers.organizations import ORGANIZATIONS
    from bot.scrapers.website_scraper import WebsiteScraper

    # Test with IEEE (first org)
    ieee = ORGANIZATIONS[0]
    scraper = WebsiteScraper(ieee)
    assert scraper.website_name == "IEEE"
    assert scraper.organization.name == "IEEE"
    print(f"  ✅ WebsiteScraper created for {scraper.website_name}")

    # Test with MSME Innovation Portal (last org)
    msme = ORGANIZATIONS[-1]
    scraper2 = WebsiteScraper(msme)
    assert scraper2.website_name == "MSME Innovation Portal"
    print(f"  ✅ WebsiteScraper created for {scraper2.website_name}")

    print("✅ WebsiteScraper test passed!")


def test_instagram_scraper():
    """Test the InstagramScraper can be instantiated."""
    print("\nTesting InstagramScraper...")

    from bot.scrapers.organizations import ORGANIZATIONS
    from bot.scrapers.instagram_scraper import InstagramScraper

    ieee = ORGANIZATIONS[0]
    scraper = InstagramScraper(ieee)
    assert scraper.website_name == "IEEE (Instagram)"
    assert scraper.organization.name == "IEEE"
    print(f"  ✅ InstagramScraper created for {scraper.website_name}")

    # Verify handle extraction logic
    handle = scraper._extract_handle(None)
    assert handle == "ieeeorg", f"Expected ieeeorg, got {handle}"
    print(f"  ✅ Instagram handle resolved: {handle}")

    print("✅ InstagramScraper test passed!")


def test_database_migration():
    """Test database creation and migration."""
    print("\nTesting database migration...")

    from bot.database.database import DatabaseService

    db_path = "data/test_bot.db"

    if os.path.exists(db_path):
        os.remove(db_path)

    db = DatabaseService(db_path)

    with db.get_connection() as conn:
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        tables = [row['name'] for row in cursor.fetchall()]
        print(f"  Tables created: {tables}")

        assert 'users' in tables
        assert 'events' in tables
        assert 'broadcast_log' in tables
        assert 'settings' in tables
        print("  ✅ All tables created")

        cursor = conn.execute(
            "SELECT value FROM settings WHERE key = 'last_check'"
        )
        row = cursor.fetchone()
        assert row['value'] == 'never'
        print("  ✅ Default setting created")

    db.set_setting('last_check', '2024-01-01T00:00:00')
    value = db.get_setting('last_check')
    assert value == '2024-01-01T00:00:00'
    print("  ✅ Setting update works")

    size = db.get_database_size()
    assert size > 0
    print(f"  ✅ Database size: {size} bytes")

    db.close()
    print("✅ Database migration test passed!")


def test_user_repository():
    """Test user repository operations."""
    print("\nTesting user repository...")

    from bot.database.database import DatabaseService
    from bot.database.user_repository import UserRepository

    db = DatabaseService("data/test_bot.db")
    repo = UserRepository(db)

    user = repo.upsert_user(
        chat_id=12345,
        username="testuser",
        first_name="Test",
        language_code="en",
    )
    assert user.chat_id == 12345
    assert user.is_active is True
    print(f"  ✅ New user created: {user.chat_id}")

    user2 = repo.upsert_user(
        chat_id=12345,
        username="testuser_updated",
        first_name="Test Updated",
        language_code="en",
    )
    assert user2.username == "testuser_updated"
    print(f"  ✅ Existing user updated: {user2.chat_id}")

    found = repo.get_user_by_chat_id(12345)
    assert found is not None
    print(f"  ✅ User found: {found.chat_id}")

    not_found = repo.get_user_by_chat_id(99999)
    assert not_found is None
    print("  ✅ Non-existent user returns None")

    repo.set_active(12345, active=False)
    inactive_user = repo.get_user_by_chat_id(12345)
    assert inactive_user.is_active is False
    print("  ✅ User deactivated")

    repo.set_active(12345, active=True)
    active_user = repo.get_user_by_chat_id(12345)
    assert active_user.is_active is True
    print("  ✅ User reactivated")

    repo.upsert_user(chat_id=67890, username="user2")
    active_users = repo.get_active_users()
    assert len(active_users) == 2
    print(f"  ✅ Active users count: {len(active_users)}")

    total = repo.get_total_count()
    assert total == 2
    print(f"  ✅ Total users: {total}")

    repo.set_active(67890, active=False)
    inactive_count = repo.get_inactive_count()
    assert inactive_count == 1
    print(f"  ✅ Inactive count: {inactive_count}")

    db.close()
    print("✅ User repository tests passed!")


def test_event_repository():
    """Test event repository operations."""
    print("\nTesting event repository...")

    from bot.database.database import DatabaseService
    from bot.database.event_repository import EventRepository
    from bot.models.event import Event

    db = DatabaseService("data/test_bot.db")
    repo = EventRepository(db)

    event = Event(
        title="Test Event",
        description="A test event",
        website="IEEE",
        url="https://example.com/event1",
    )
    saved = repo.save_event(event)
    assert saved is not None
    assert saved.event_id is not None
    print(f"  ✅ New event saved: {saved.title} (ID: {saved.event_id})")

    duplicate = repo.save_event(event)
    assert duplicate is None
    print("  ✅ Duplicate event correctly rejected")

    event2 = Event(
        title="Another Event",
        description="Another test event",
        website="ACM",
        url="https://example.com/event2",
    )
    saved2 = repo.save_event(event2)
    assert saved2 is not None
    print(f"  ✅ Second event saved: {saved2.title}")

    exists = repo.event_exists("Test Event", "IEEE", "https://example.com/event1")
    assert exists is True
    print("  ✅ Event exists check works")

    not_exists = repo.event_exists("Fake", "Fake", "https://fake.com")
    assert not_exists is False
    print("  ✅ Non-existent event correctly identified")

    count = repo.get_total_count()
    assert count == 2
    print(f"  ✅ Total events: {count}")

    ieee_events = repo.get_events_by_website("IEEE")
    assert len(ieee_events) == 1
    assert ieee_events[0].website == "IEEE"
    print(f"  ✅ Events by website: {len(ieee_events)}")

    db.close()
    print("✅ Event repository tests passed!")


if __name__ == "__main__":
    print("=" * 55)
    print("Tech Opportunity Alert Bot - Testing Suite")
    print("=" * 55)

    try:
        test_imports()
        test_organizations()
        test_website_scraper()
        test_instagram_scraper()
        test_database_migration()
        test_user_repository()
        test_event_repository()

        print("\n" + "=" * 55)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 55)

        # Clean up test database
        if os.path.exists("data/test_bot.db"):
            os.remove("data/test_bot.db")
            print("\nTest database cleaned up")

    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)