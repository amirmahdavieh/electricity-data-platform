import argparse
import logging

from datetime import date, datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from tempfile import TemporaryDirectory

from extraction.smard import download_csv, to_timestamp
from extraction.config import (
    GENERATION_MODULE_IDS,
    PRICE_MODULE_IDS
)

from ingestion.column_mappings import (
    GENERATION_MAPPING,
    PRICE_MAPPING
)

from ingestion.pipeline import ingest_with_storage
from ingestion.storage import verify_bucket
from ingestion.logging_config import configure_logging


logger = logging.getLogger(__name__)

def get_month_range(year, month):

    start_date = date(year, month, 1)

    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)

    today = datetime.now(ZoneInfo("Europe/Berlin")).date()

    if end_date > today:
        raise ValueError("Only completed months can be processed")

    expected_hours = (end_date - start_date).days * 24

    actual_hours = (
        to_timestamp(end_date.isoformat())
        - to_timestamp(start_date.isoformat())
    ) // 3600000

    if actual_hours != expected_hours:
        raise ValueError("DST transition months are not supported yet")

    return start_date, end_date



def run_month(year, month):

    start_date, end_date = get_month_range(year, month)

    month_path = start_date.strftime("%Y/%m")

    file_suffix = (
        f"{start_date:%Y%m%d}0000_"
        f"{end_date:%Y%m%d}0000_Hour.csv"
    )

    generation_filename = f"Actual_generation_{file_suffix}"
    price_filename = f"Day-ahead_prices_{file_suffix}"

    verify_bucket()

    logger.info("Starting pipeline for %s", month_path)

    with TemporaryDirectory() as temp_dir:

        generation_file = download_csv(
            GENERATION_MODULE_IDS,
            start_date.isoformat(),
            end_date.isoformat(),
            Path(temp_dir) / generation_filename
        )

        ingest_with_storage(
            generation_file,
            f"smard/generation/{month_path}/{generation_filename}",
            "electricity_generation",
            GENERATION_MAPPING
        )

        price_file = download_csv(
            PRICE_MODULE_IDS,
            start_date.isoformat(),
            end_date.isoformat(),
            Path(temp_dir) / price_filename
        )

        ingest_with_storage(
            price_file,
            f"smard/day_ahead_prices/{month_path}/{price_filename}",
            "day_ahead_prices",
            PRICE_MAPPING
        )

    logger.info("Temporary extraction directory cleaned up")
    logger.info("Pipeline completed successfully")


def main():

    configure_logging()

    parser = argparse.ArgumentParser()

    parser.add_argument("year", type=int)
    parser.add_argument("month", type=int)

    args = parser.parse_args()

    run_month(args.year, args.month)


if __name__ == "__main__":
    main()