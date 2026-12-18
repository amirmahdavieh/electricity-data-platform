import pytest

from uuid import uuid4
from contextlib import nullcontext

from ingestion import idempotency
from ingestion.database import get_connection
from ingestion.idempotency import is_version_ingested


@pytest.fixture
def ingestion_data(monkeypatch):

    monkeypatch.setenv("POSTGRES_DB", "electricity_test_db")

    with get_connection() as connection:

        connection.autocommit = False

        with connection.cursor() as cursor:

            cursor.execute("SELECT current_database()")

            assert cursor.fetchone()[0] == "electricity_test_db"

            storage_info = {
                "bucket_name": "electricity-test-data",
                "object_name": f"tests/{uuid4()}/generation.csv",
                "version_id": "version-1",
                "checksum": "a" * 64
            }

            try:

                cursor.execute(
                    """
                    INSERT INTO metadata.ingestion_runs (
                        source_file,
                        storage_bucket,
                        object_name,
                        object_version_id,
                        checksum_sha256,
                        loaded_row_count
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        "generation.csv",
                        storage_info["bucket_name"],
                        storage_info["object_name"],
                        storage_info["version_id"],
                        storage_info["checksum"],
                        2
                    )
                )

                ingestion_id = cursor.fetchone()[0]

                cursor.execute(
                    """
                    INSERT INTO raw.electricity_generation (
                        start_time,
                        end_time,
                        wind_onshore_mwh,
                        ingestion_id
                    )
                    VALUES
                        (
                            '2099-01-01 00:00:00+00',
                            '2099-01-01 01:00:00+00',
                            100,
                            %s
                        ),
                        (
                            '2099-01-01 01:00:00+00',
                            '2099-01-01 02:00:00+00',
                            150,
                            %s
                        )
                    """,
                    (ingestion_id, ingestion_id)
                )

                monkeypatch.setattr(
                    idempotency,
                    "get_connection",
                    lambda: nullcontext(connection)
                )

                yield connection, storage_info, ingestion_id

            finally:

                connection.rollback()


def test_already_ingested(ingestion_data):

    connection, storage_info, ingestion_id = ingestion_data

    assert is_version_ingested(
        "electricity_generation",
        storage_info
    ) is True


def test_new_file(ingestion_data):

    connection, storage_info, ingestion_id = ingestion_data

    storage_info["object_name"] = "tests/new_generation.csv"

    assert is_version_ingested(
        "electricity_generation",
        storage_info
    ) is False


def test_new_version(ingestion_data):

    connection, storage_info, ingestion_id = ingestion_data

    storage_info["version_id"] = "version-2"

    assert is_version_ingested(
        "electricity_generation",
        storage_info
    ) is False


def test_changed_checksum(ingestion_data):

    connection, storage_info, ingestion_id = ingestion_data

    storage_info["checksum"] = "b" * 64

    assert is_version_ingested(
        "electricity_generation",
        storage_info
    ) is False


def test_missing_rows(ingestion_data):

    connection, storage_info, ingestion_id = ingestion_data

    with connection.cursor() as cursor:

        cursor.execute(
            """
            DELETE FROM raw.electricity_generation
            WHERE ingestion_id = %s
              AND start_time = '2099-01-01 00:00:00+00'
            """,
            (ingestion_id,)
        )

    assert is_version_ingested(
        "electricity_generation",
        storage_info
    ) is False


def test_missing_row_count(ingestion_data):

    connection, storage_info, ingestion_id = ingestion_data

    with connection.cursor() as cursor:

        cursor.execute(
            """
            UPDATE metadata.ingestion_runs
            SET loaded_row_count = NULL
            WHERE id = %s
            """,
            (ingestion_id,)
        )

    assert is_version_ingested(
        "electricity_generation",
        storage_info
    ) is False


def test_missing_version(ingestion_data):

    connection, storage_info, ingestion_id = ingestion_data

    storage_info["version_id"] = None

    assert is_version_ingested(
        "electricity_generation",
        storage_info
    ) is False