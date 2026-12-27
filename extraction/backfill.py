import argparse
import logging

from datetime import datetime
from extraction.pipeline import run_month, get_month_range
from ingestion.logging_config import configure_logging


logger = logging.getLogger(__name__)


def backfill(start_month, end_month):

    current_month = datetime.strptime(
        start_month, "%Y-%m"
    ).date()

    last_month = datetime.strptime(
        end_month, "%Y-%m"
    ).date()

    if current_month > last_month:
        raise ValueError("End month must not be before start month")

    months = []

    while current_month <= last_month:

        start_date, next_month = get_month_range(
            current_month.year,
            current_month.month
        )

        months.append(start_date)

        current_month = next_month

    logger.info("Starting backfill of %s months", len(months))

    for month in months:

        logger.info("Processing month: %s", month.strftime("%Y-%m"))

        run_month(month.year, month.month)

    logger.info("Backfill completed successfully")


def main():

    configure_logging()

    parser = argparse.ArgumentParser()

    parser.add_argument("start_month")
    parser.add_argument("end_month")

    args = parser.parse_args()

    backfill(args.start_month, args.end_month)


if __name__ == "__main__":
    main()