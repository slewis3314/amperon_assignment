from datetime import datetime, timedelta, timezone
import logging
import os
from apscheduler.schedulers.blocking import BlockingScheduler

from tomorrow.db import Database
from tomorrow.scraper import Scraper

# configure logging
logging.basicConfig(
    level=logging.DEBUG, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)

logging.info("WELCOME!")


def fetch_weather():
    db = Database()
    scraper = Scraper()
    db.metadata.create_all(db.engine)

    with db.engine.begin() as conn:
        locations = db.get_locations_table(conn)
        now = datetime.now(timezone.utc)
        start = (now - timedelta(days=1)).replace(minute=0, second=0, microsecond=0)
        end = (now + timedelta(days=5)).replace(minute=0, second=0, microsecond=0)
        start_iso = start.isoformat()
        end_iso = end.isoformat()
        data = scraper.run(locations, start_iso, end_iso)
        db.bulk_insert_into_weather_table(conn, data)
        logger.info(f"Inserted {len(data)} weather data points.")


if __name__ == "__main__":
    if not os.getenv("TOMORROW_API_KEY"):
        logger.error("TOMORROW_API_KEY environment variable not set. Exiting.")
        exit(1)
    # run once immediately
    fetch_weather()

    # then schedule hourly
    scheduler = BlockingScheduler()
    scheduler.add_job(fetch_weather, "interval", hours=1)
    logger.info("Scheduler started — running fetch_weather every hour.")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Shutting down scheduler.")
