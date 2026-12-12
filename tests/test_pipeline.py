import csv
import pytest

from decimal import Decimal

from ingestion.database import get_connection
from ingestion.pipeline import ingest_file
from ingestion.column_mappings import GENERATION_MAPPING, PRICE_MAPPING


def create_test_csv(file_path, mapping, values):
    with open(file_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(mapping.keys()),
            delimiter=";"
        )

        writer.writeheader()

        row = {}

        for csv_column, db_column in mapping.items():
            row[csv_column] = values.get(db_column, "-")

        writer.writerow(row)


def test_generation_pipeline(test_database, tmp_path):
    file_path = tmp_path / "generation.csv"

    values = {
        "start_time": "Nov 1, 2026 12:00 AM",
        "end_time": "Nov 1, 2026 01:00 AM",
        "biomass_mwh": "1,250.50"
    }

    create_test_csv(file_path, GENERATION_MAPPING, values)

    ingest_file(
        file_path,
        "electricity_generation",
        GENERATION_MAPPING
    )

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT biomass_mwh, nuclear_mwh
                FROM raw.electricity_generation
            """)

            result = cursor.fetchall()

    assert result == [(Decimal("1250.50"), None)]


def test_price_pipeline(test_database, tmp_path):
    file_path = tmp_path / "prices.csv"

    values = {
        "start_time": "Nov 1, 2026 12:00 AM",
        "end_time": "Nov 1, 2026 01:00 AM",
        "germany_luxembourg_eur_mwh": "-25.50"
    }

    create_test_csv(file_path, PRICE_MAPPING, values)

    ingest_file(
        file_path,
        "day_ahead_prices",
        PRICE_MAPPING
    )

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT germany_luxembourg_eur_mwh
                FROM raw.day_ahead_prices
            """)

            result = cursor.fetchall()

    assert result == [(Decimal("-25.50"),)]


def test_repeated_ingestion(test_database, tmp_path):
    file_path = tmp_path / "generation.csv"

    values = {
        "start_time": "Nov 1, 2026 12:00 AM",
        "end_time": "Nov 1, 2026 01:00 AM",
        "biomass_mwh": "1250.50"
    }

    create_test_csv(file_path, GENERATION_MAPPING, values)

    for i in range(2):
        ingest_file(
            file_path,
            "electricity_generation",
            GENERATION_MAPPING
        )

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM raw.electricity_generation
            """)

            row_count = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM metadata.ingestion_runs
            """)

            ingestion_count = cursor.fetchone()[0]

    assert row_count == 1
    assert ingestion_count == 2


def test_invalid_csv_pipeline(test_database, tmp_path):
    file_path = tmp_path / "invalid.csv"

    file_path.write_text(
        "Start date;Biomass\n"
        "Nov 1, 2026 12:00 AM;1250.50\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Missing column"):
        ingest_file(
            file_path,
            "electricity_generation",
            GENERATION_MAPPING
        )

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM raw.electricity_generation
            """)

            row_count = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM metadata.ingestion_runs
            """)

            ingestion_count = cursor.fetchone()[0]

    assert row_count == 0
    assert ingestion_count == 0