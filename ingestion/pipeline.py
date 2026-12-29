import logging

from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion.csv_reader import read_csv
from ingestion.column_mappings import GENERATION_MAPPING, PRICE_MAPPING
from ingestion.parser import map_columns, parse_rows
from ingestion.validator import validate_columns, validate_rows
from ingestion.loader import load_rows
from ingestion.storage import upload_file, download_file, verify_bucket
from ingestion.logging_config import configure_logging
from ingestion.idempotency import is_version_ingested
from ingestion.locking import ingestion_lock
from ingestion.hourly_coverage import validate_hourly_coverage


logger = logging.getLogger(__name__)


def ingest_file(file_path, table_name, column_mapping, storage_info=None, start_date=None, end_date=None):

    logger.info("Processing: %s", file_path)

    rows = read_csv(file_path)

    validate_columns(rows, column_mapping)

    mapped_rows = map_columns(rows, column_mapping)

    parsed_rows = parse_rows(
        mapped_rows,
        start_date,
        end_date
    )

    validate_rows(parsed_rows)

    if start_date is not None:

        validate_hourly_coverage(
            parsed_rows,
            start_date,
            end_date
        )

    ingestion_id = load_rows(
        parsed_rows,
        table_name,
        Path(file_path).name,
        storage_info
    )

    logger.info("Ingestion ID: %s", ingestion_id)
    logger.info("Processed rows: %s", len(parsed_rows))
    logger.info("Ingestion completed successfully")

    return ingestion_id


def ingest_with_storage(file_path, object_name, table_name, column_mapping, start_date=None, end_date=None):

    logger.info("Waiting for ingestion lock: %s", table_name)

    with ingestion_lock(table_name):

        logger.info("Ingestion lock acquired: %s", table_name)
        logger.info("Starting ingestion: %s", table_name)

        storage_info = upload_file(file_path, object_name)

        logger.info("Object: %s", storage_info["object_name"])
        logger.info("Version ID: %s", storage_info["version_id"])
        logger.info("Checksum: %s", storage_info["checksum"])
        logger.info("Uploaded: %s", storage_info["uploaded"])

        if is_version_ingested(table_name, storage_info):

            logger.info(
                "Ingestion skipped, object version already loaded: %s",
                object_name
            )

            return None

        with TemporaryDirectory() as temp_dir:

            downloaded_file = Path(temp_dir) / Path(file_path).name

            download_file(
                storage_info["object_name"],
                downloaded_file,
                storage_info["version_id"]
            )

            ingestion_id = ingest_file(
                downloaded_file,
                table_name,
                column_mapping,
                storage_info,
                start_date,
                end_date
            )

        logger.info("Temporary directory cleaned up")

        return ingestion_id


def main():

    configure_logging()

    logger.info("Starting electricity ingestion pipeline")

    try:

        verify_bucket()

        ingest_with_storage(
            "data/raw/Actual_generation_202611010000_202612010000_Hour.csv",
            "smard/generation/2026/11/Actual_generation_202611010000_202612010000_Hour.csv",
            "electricity_generation",
            GENERATION_MAPPING,
            "2026-11-01",
            "2026-12-01"
        )

        ingest_with_storage(
            "data/raw/Day-ahead_prices_202611010000_202612010000_Hour.csv",
            "smard/day_ahead_prices/2026/11/Day-ahead_prices_202611010000_202612010000_Hour.csv",
            "day_ahead_prices",
            PRICE_MAPPING,
            "2026-11-01",
            "2026-12-01"
        )

    except Exception:

        logger.exception("Electricity ingestion pipeline failed")

        raise

    logger.info("Electricity ingestion pipeline completed successfully")