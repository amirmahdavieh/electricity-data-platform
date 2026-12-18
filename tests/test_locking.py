import pytest

from ingestion.database import get_connection
from ingestion.locking import ingestion_lock, LOCK_IDS


@pytest.fixture
def test_connection(monkeypatch):

    monkeypatch.setenv(
        "POSTGRES_DB",
        "electricity_test_db"
    )

    with get_connection() as connection:

        connection.autocommit = True

        with connection.cursor() as cursor:

            cursor.execute("SELECT current_database()")

            assert cursor.fetchone()[0] == "electricity_test_db"

        yield connection


def test_concurrent_lock(test_connection):

    table_name = "electricity_generation"

    lock_id = LOCK_IDS[table_name]

    with ingestion_lock(table_name):

        with test_connection.cursor() as cursor:

            cursor.execute(
                "SELECT pg_try_advisory_lock(%s)",
                (lock_id,)
            )

            assert cursor.fetchone()[0] is False


def test_lock_released(test_connection):

    table_name = "electricity_generation"

    lock_id = LOCK_IDS[table_name]

    with ingestion_lock(table_name):
        pass

    with test_connection.cursor() as cursor:

        cursor.execute(
            "SELECT pg_try_advisory_lock(%s)",
            (lock_id,)
        )

        assert cursor.fetchone()[0] is True

        cursor.execute(
            "SELECT pg_advisory_unlock(%s)",
            (lock_id,)
        )


def test_lock_released_after_error(test_connection):

    table_name = "electricity_generation"

    lock_id = LOCK_IDS[table_name]

    with pytest.raises(RuntimeError):

        with ingestion_lock(table_name):

            raise RuntimeError("Simulated ingestion failure")

    with test_connection.cursor() as cursor:

        cursor.execute(
            "SELECT pg_try_advisory_lock(%s)",
            (lock_id,)
        )

        assert cursor.fetchone()[0] is True

        cursor.execute(
            "SELECT pg_advisory_unlock(%s)",
            (lock_id,)
        )