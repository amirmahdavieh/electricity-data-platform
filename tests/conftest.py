import pytest
from ingestion.database import get_connection
from uuid import uuid4
from ingestion.storage import get_storage_client, get_bucket_name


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


@pytest.fixture
def test_storage(monkeypatch):

    monkeypatch.setenv("MINIO_ROLE", "test")
    monkeypatch.setenv("MINIO_BUCKET", "electricity-test-data")

    client = get_storage_client()
    bucket_name = get_bucket_name()

    if bucket_name != "electricity-test-data":
        raise RuntimeError("Incorrect test bucket")

    if not client.bucket_exists(bucket_name):
        raise RuntimeError("Test bucket does not exist")

    prefix = f"tests/{uuid4()}/"

    yield prefix

    objects = client.list_objects(
        bucket_name,
        prefix=prefix,
        recursive=True,
        include_version=True
    )

    for obj in objects:

        client.remove_object(
            bucket_name,
            obj.object_name,
            version_id=obj.version_id
        )