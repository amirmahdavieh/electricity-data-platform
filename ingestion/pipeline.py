from pathlib import Path

from ingestion.csv_reader import read_csv
from ingestion.column_mappings import GENERATION_MAPPING, PRICE_MAPPING
from ingestion.parser import map_columns, parse_rows
from ingestion.validator import validate_columns, validate_rows
from ingestion.loader import load_rows


def ingest_file(file_path, table_name, column_mapping):

    print("Processing:", file_path)

    rows = read_csv(file_path)

    validate_columns(rows, column_mapping)

    mapped_rows = map_columns(rows, column_mapping)

    parsed_rows = parse_rows(mapped_rows)

    validate_rows(parsed_rows)

    ingestion_id = load_rows(
        parsed_rows,
        table_name,
        Path(file_path).name
    )

    print("Ingestion ID:", ingestion_id)
    print("Processed rows:", len(parsed_rows))
    print("Ingestion completed successfully")


def main():
    
    ingest_file(
        "data/raw/Actual_generation_202611010000_202612010000_Hour.csv",
        "electricity_generation",
        GENERATION_MAPPING
    )

    ingest_file(
        "data/raw/Day-ahead_prices_202611010000_202612010000_Hour.csv",
        "day_ahead_prices",
        PRICE_MAPPING
    )


if __name__ == "__main__":
    main()