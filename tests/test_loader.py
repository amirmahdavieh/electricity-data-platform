import pytest
import psycopg

from datetime import datetime, timedelta, timezone
from decimal import Decimal

from ingestion.database import get_connection
from ingestion.loader import load_rows


def create_test_row():
    start_time = datetime(
        2026, 11, 1, 0, 0,
        tzinfo=timezone.utc
    )

    return {
        "start_time": start_time,
        "end_time": start_time + timedelta(hours=1),
        "biomass_mwh": Decimal("1250.50")
    }


def count_records(table_name):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            query = psycopg.sql.SQL(
                "SELECT COUNT(*) FROM {}.{}"
            ).format(
                psycopg.sql.Identifier(table_name.split(".")[0]),
                psycopg.sql.Identifier(table_name.split(".")[1])
            )

            cursor.execute(query)

            return cursor.fetchone()[0]


def test_insert_rows(test_database):
    rows = [create_test_row()]

    load_rows(
        rows,
        "electricity_generation",
        "test.csv"
    )

    assert count_records("raw.electricity_generation") == 1


def test_upsert_rows(test_database):
    row = create_test_row()

    load_rows(
        [row],
        "electricity_generation",
        "test.csv"
    )

    row["biomass_mwh"] = Decimal("2000.00")

    load_rows(
        [row],
        "electricity_generation",
        "updated_test.csv"
    )

    assert count_records("raw.electricity_generation") == 1

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT biomass_mwh
                FROM raw.electricity_generation
            """)

            result = cursor.fetchone()[0]

    assert result == Decimal("2000.00")


def test_ingestion_metadata(test_database):
    ingestion_id = load_rows(
        [create_test_row()],
        "electricity_generation",
        "test.csv"
    )

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT source_file
                FROM metadata.ingestion_runs
                WHERE id = %s
            """, (ingestion_id,))

            result = cursor.fetchone()[0]

    assert result == "test.csv"
    assert count_records("metadata.ingestion_runs") == 1


def test_transaction_rollback(test_database):
    valid_row = create_test_row()
    invalid_row = create_test_row()

    invalid_row["start_time"] += timedelta(hours=1)
    invalid_row["end_time"] = invalid_row["start_time"]

    with pytest.raises(psycopg.errors.CheckViolation):
        load_rows(
            [valid_row, invalid_row],
            "electricity_generation",
            "invalid_test.csv"
        )

    assert count_records("raw.electricity_generation") == 0
    assert count_records("metadata.ingestion_runs") == 0


def test_empty_dataset(test_database):
    with pytest.raises(ValueError, match="Cannot load an empty dataset"):
        load_rows(
            [],
            "electricity_generation",
            "empty.csv"
        )

    assert count_records("metadata.ingestion_runs") == 0


def test_storage_metadata(test_database):
    start_time = datetime(
        2026, 11, 1, tzinfo=timezone.utc
    )

    rows = [
        {
            "start_time": start_time,
            "end_time": start_time + timedelta(hours=1),
            "biomass_mwh": Decimal("1250.50")
        }
    ]

    storage_info = {
        "bucket_name": "electricity-raw-data",
        "object_name": "smard/generation/test.csv",
        "version_id": "test-version-123",
        "checksum": "a" * 64,
        "uploaded": True
    }

    ingestion_id = load_rows(
        rows,
        "electricity_generation",
        "test.csv",
        storage_info
    )

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    storage_bucket,
                    object_name,
                    object_version_id,
                    checksum_sha256
                FROM metadata.ingestion_runs
                WHERE id = %s
                """,
                (ingestion_id,)
            )

            result = cursor.fetchone()

    assert result == (
        "electricity-raw-data",
        "smard/generation/test.csv",
        "test-version-123",
        "a" * 64
    )