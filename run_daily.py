from __future__ import annotations

import time

import schedule

from app.config import load_settings
from app.pipeline import run_pipeline



def main() -> None:
    settings = load_settings()
    schedule_time = f"{settings.schedule_hour_utc:02d}:{settings.schedule_minute_utc:02d}"

    print(f"Scheduler started. Will run every day at {schedule_time} UTC.")
    schedule.every().day.at(schedule_time).do(run_pipeline)

    run_pipeline()

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    main()
