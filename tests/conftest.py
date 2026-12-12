import pytest

from ingestion.database import get_connection


@pytest.fixture
def test_database(monkeypatch):
    monkeypatch.setenv("POSTGRES_DB", "electricity_test_db")

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT current_database()")

            if cursor.fetchone()[0] != "electricity_test_db":
                raise RuntimeError("Incorrect test database")

            cursor.execute("""
                TRUNCATE TABLE
                    raw.electricity_generation,
                    raw.day_ahead_prices,
                    metadata.ingestion_runs
                RESTART IDENTITY
            """)

    yield