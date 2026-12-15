from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion.csv_reader import read_csv
from ingestion.column_mappings import GENERATION_MAPPING, PRICE_MAPPING
from ingestion.parser import map_columns, parse_rows
from ingestion.validator import validate_columns, validate_rows
from ingestion.loader import load_rows
from ingestion.storage import upload_file, download_file, verify_bucket


def ingest_file(file_path, table_name, column_mapping, storage_info=None):

    print("Processing:", file_path)

    rows = read_csv(file_path)

    validate_columns(rows, column_mapping)

    mapped_rows = map_columns(rows, column_mapping)

    parsed_rows = parse_rows(mapped_rows)

    validate_rows(parsed_rows)

    ingestion_id = load_rows(
        parsed_rows,
        table_name,
        Path(file_path).name,
        storage_info
    )

    print("Ingestion ID:", ingestion_id)
    print("Processed rows:", len(parsed_rows))
    print("Ingestion completed successfully")

    return ingestion_id


def ingest_with_storage(file_path, object_name, table_name, column_mapping):

    storage_info = upload_file(file_path, object_name)

    print("Object:", storage_info["object_name"])
    print("Version ID:", storage_info["version_id"])
    print("Checksum:", storage_info["checksum"])
    print("Uploaded:", storage_info["uploaded"])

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
            storage_info
        )

    return ingestion_id


def main():

    verify_bucket()

    ingest_with_storage(
        "data/raw/Actual_generation_202611010000_202612010000_Hour.csv",
        "smard/generation/2026/11/Actual_generation_202611010000_202612010000_Hour.csv",
        "electricity_generation",
        GENERATION_MAPPING
    )

    ingest_with_storage(
        "data/raw/Day-ahead_prices_202611010000_202612010000_Hour.csv",
        "smard/day_ahead_prices/2026/11/Day-ahead_prices_202611010000_202612010000_Hour.csv",
        "day_ahead_prices",
        PRICE_MAPPING
    )


if __name__ == "__main__":
    main()