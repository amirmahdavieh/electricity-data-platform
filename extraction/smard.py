import requests
import time
import logging

from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

from extraction.config import (
    SMARD_URL,
    GENERATION_MODULE_IDS,
    PRICE_MODULE_IDS,
    REQUEST_TIMEOUT,
    MAX_ATTEMPTS,
    RETRY_DELAY,
    RETRYABLE_STATUS_CODES
)

from ingestion.logging_config import configure_logging

logger = logging.getLogger(__name__)


def to_timestamp(date_string):

    date = datetime.strptime(date_string, "%Y-%m-%d")

    date = date.replace(
        tzinfo=ZoneInfo("Europe/Berlin")
    )

    return int(date.timestamp() * 1000)


def build_payload(module_ids, start_date, end_date):

    timestamp_from = to_timestamp(start_date)
    timestamp_to = to_timestamp(end_date)

    if timestamp_from >= timestamp_to:
        raise ValueError("End date must be after start date")

    return {
        "request_form": [
            {
                "format": "CSV",
                "language": "en",
                "moduleIds": module_ids,
                "region": "DE",
                "resolution": "hour",
                "timestamp_from": timestamp_from,
                "timestamp_to": timestamp_to,
                "type": "discrete"
            }
        ]
    }


def send_request(payload):

    for attempt in range(1, MAX_ATTEMPTS + 1):

        logger.info(
            "SMARD request attempt %s/%s",
            attempt,
            MAX_ATTEMPTS
        )

        try:

            response = requests.post(
                SMARD_URL,
                json=payload,
                timeout=REQUEST_TIMEOUT
            )

        except (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout
        ) as error:

            if attempt == MAX_ATTEMPTS:
                raise

            logger.warning("Request failed: %s", error)

        else:

            if (
                response.status_code not in RETRYABLE_STATUS_CODES
                or attempt == MAX_ATTEMPTS
                or "Retry-After" in response.headers
            ):
                response.raise_for_status()
                return response

            logger.warning(
                "SMARD returned HTTP %s",
                response.status_code
            )

        delay = RETRY_DELAY * (2 ** (attempt - 1))

        logger.info("Retrying in %s seconds", delay)

        time.sleep(delay)


def download_csv(module_ids, start_date, end_date, file_path):

    payload = build_payload(
        module_ids,
        start_date,
        end_date
    )

    response = send_request(payload)

    content_type = response.headers.get("Content-Type", "")
    content_type = content_type.split(";")[0].strip().lower()

    if content_type not in ["application/octet-stream", "text/csv"]:
        raise ValueError("Unexpected response format")

    if not response.content:
        raise ValueError("Downloaded file is empty")

    file_path = Path(file_path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path.write_bytes(response.content)

    logger.info("Downloaded file: %s", file_path)

    return file_path


if __name__ == "__main__":

    configure_logging()

    generation_file = download_csv(
        GENERATION_MODULE_IDS,
        "2026-11-01",
        "2026-12-01",
        "data/extracted/Actual_generation_202611010000_202612010000_Hour.csv"
    )

    print("Downloaded:", generation_file)

    price_file = download_csv(
        PRICE_MODULE_IDS,
        "2026-11-01",
        "2026-12-01",
        "data/extracted/Day-ahead_prices_202611010000_202612010000_Hour.csv"
    )

    print("Downloaded:", price_file)