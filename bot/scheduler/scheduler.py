"""
Scheduler service for the TN Startup Alert Bot.

Runs periodic checks of monitored websites and broadcasts new events.
"""

import asyncio
import threading
import time
from datetime import datetime
from typing import Callable, Optional

from bot.services.broadcast_service import BroadcastService
from bot.services.event_service import EventService
from bot.services.scraper_service import ScraperService
from bot.utils.logger import LoggerService

logger = LoggerService.get_logger(__name__)


class SchedulerService:
    """
    Scheduler that periodically checks for new events.

    Every N minutes:
    1. Run all registered scrapers
    2. Save new events to database
    3. Broadcast new events to all active subscribers
    """

    def __init__(
        self,
        scraper_service: ScraperService,
        event_service: EventService,
        broadcast_service: BroadcastService,
        interval_minutes: int = 15,
        on_check_complete: Optional[Callable] = None,
    ):
        """
        Initialize the scheduler.

        Args:
            scraper_service: Scraper service instance
            event_service: Event service instance
            broadcast_service: Broadcast service instance
            interval_minutes: Check interval in minutes
            on_check_complete: Optional callback after each check cycle
        """
        self.scraper_service = scraper_service
        self.event_service = event_service
        self.broadcast_service = broadcast_service
        self.interval_minutes = interval_minutes
        self.on_check_complete = on_check_complete
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None

    def start(self) -> None:
        """Start the scheduler in a background thread."""
        if self._running:
            logger.warning("Scheduler is already running")
            return

        self._running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        logger.info(
            f"Scheduler started (interval: {self.interval_minutes} minutes)"
        )

    def stop(self) -> None:
        """Stop the scheduler."""
        self._running = False
        logger.info("Scheduler stopping...")

    def _run_loop(self) -> None:
        """Run the scheduler loop in a background thread."""
        # Create a new event loop for this thread
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)

        try:
            self._loop.run_until_complete(self._scheduler_loop())
        except Exception as e:
            logger.error(f"Scheduler loop error: {e}")
        finally:
            self._loop.close()

    async def _scheduler_loop(self) -> None:
        """Main scheduler loop."""
        while self._running:
            try:
                await self._run_check_cycle()
            except Exception as e:
                logger.error(f"Check cycle failed: {e}")

            # Wait for the next interval
            for _ in range(self.interval_minutes * 60):
                if not self._running:
                    break
                time.sleep(1)

    async def _run_check_cycle(self) -> None:
        """
        Run a complete check cycle:
        1. Scrape all websites
        2. Save new events
        3. Broadcast new events
        """
        logger.info("=== Starting check cycle ===")

        # Step 1: Scrape all websites
        results = self.scraper_service.scrape_all()
        total_found = sum(len(events) for events in results.values())
        logger.info(f"Scraping complete: {total_found} events found")

        if total_found == 0:
            logger.info("No events found. Skipping save and broadcast.")
            self._notify_complete(0, 0)
            return

        # Step 2: Process and save new events
        new_events = []
        for website, events in results.items():
            for event in events:
                saved = self.event_service.process_new_event(event)
                if saved:
                    new_events.append(saved)

        logger.info(f"New events saved: {len(new_events)}")

        if not new_events:
            logger.info("No new events to broadcast")
            self._notify_complete(total_found, 0)
            return

        # Step 3: Broadcast each new event
        for event in new_events:
            result = self.broadcast_service.broadcast_event(
                event=event,
                channel_name='telegram',
            )
            logger.info(f"Broadcast result: {result}")

        logger.info(f"=== Check cycle complete: {len(new_events)} new events broadcast ===")
        self._notify_complete(total_found, len(new_events))

    def _notify_complete(self, total_found: int, new_saved: int) -> None:
        """Notify that a check cycle completed."""
        if self.on_check_complete:
            try:
                self.on_check_complete(total_found, new_saved)
            except Exception as e:
                logger.error(f"Check complete callback error: {e}")