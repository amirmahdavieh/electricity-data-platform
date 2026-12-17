import os

from pathlib import Path
from minio import Minio


KEYS = Path.home() / ".electricity-data-platform"

BUCKETS = {
    "ingestion": "electricity-raw-data",
    "test": "electricity-test-data"
}


def local_endpoint():

    endpoint = os.environ["MINIO_ENDPOINT"]

    if endpoint not in ("localhost:9000", "127.0.0.1:9000"):
        raise ValueError("This setup supports local MinIO on port 9000 only.")

    return endpoint


def client_for(role):

    if role not in BUCKETS:
        raise ValueError("Unknown MinIO role")

    key_file = KEYS / (role + ".key")

    if not key_file.exists():
        raise RuntimeError("Run python setup_minio_access.py first.")

    username, password = key_file.read_text(
        encoding="utf-8"
    ).splitlines()

    return Minio(
        endpoint=local_endpoint(),
        access_key=username,
        secret_key=password,
        secure=False
    )


def project_client():

    role = os.getenv("MINIO_ROLE", "ingestion")

    if BUCKETS.get(role) != os.environ["MINIO_BUCKET"]:
        raise ValueError("MinIO role and bucket do not match.")

    return client_for(role)