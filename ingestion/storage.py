import os
import logging

from pathlib import Path
from minio import Minio
from dotenv import load_dotenv
from minio.error import S3Error
from ingestion.checksum import calculate_checksum, verify_checksum
from ingestion.logging_config import configure_logging

load_dotenv()

logger = logging.getLogger(__name__)


def get_storage_client():
    return Minio(
        endpoint=os.environ["MINIO_ENDPOINT"],
        access_key=os.environ["MINIO_ROOT_USER"],
        secret_key=os.environ["MINIO_ROOT_PASSWORD"],
        secure=False
    )


def get_bucket_name():
    return os.environ["MINIO_BUCKET"]


def verify_bucket():

    client = get_storage_client()
    bucket_name = get_bucket_name()

    if not client.bucket_exists(bucket_name):
        raise ValueError(f"Bucket does not exist: {bucket_name}")

    logger.info("Bucket verified: %s", bucket_name)

    return bucket_name


def get_object_info(object_name, version_id=None):

    client = get_storage_client()
    bucket_name = get_bucket_name()

    try:
        return client.stat_object(
            bucket_name=bucket_name,
            object_name=object_name,
            version_id=version_id
        )

    except S3Error as error:
        if error.code == "NoSuchKey":
            return None

        raise


# Uploads a local file to MinIO only if the object does not exist
# or its SHA-256 checksum differs from the stored checksum
def upload_file(file_path, object_name):

    if not Path(file_path).is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    bucket_name = get_bucket_name()

    checksum = calculate_checksum(file_path)        # Calculates the SHA-256 hash of the local CSV file

    existing_object = get_object_info(object_name)

    if existing_object is not None:
        existing_checksum = existing_object.metadata.get(
            "x-amz-meta-sha256"
        )

        if existing_checksum == checksum:

            logger.info("Upload skipped, checksum unchanged: %s", object_name)

            return {
                "bucket_name": bucket_name,
                "object_name": object_name,
                "version_id": existing_object.version_id,
                "checksum": checksum,
                "uploaded": False
            }

    client = get_storage_client()

    result = client.fput_object(
        bucket_name=bucket_name,
        object_name=object_name,
        file_path=str(file_path),
        content_type="text/csv",        # Format of the stored file
        metadata={"sha256": checksum}   # Stores the file's SHA-256 checksum as custom metadata
    )

    logger.info("Object uploaded successfully: %s", object_name)

    return {
        "bucket_name": bucket_name,
        "object_name": result.object_name,
        "version_id": result.version_id,
        "checksum": checksum,
        "uploaded": True
    }


def download_file(object_name, file_path, version_id=None):

    client = get_storage_client()
    bucket_name = get_bucket_name()

    object_info = get_object_info(object_name, version_id)

    if object_info is None:
        raise FileNotFoundError(f"Object not found: {object_name}")

    expected_checksum = object_info.metadata.get(
        "x-amz-meta-sha256"
    )

    if expected_checksum is None:
        raise ValueError(f"Checksum metadata missing: {object_name}")

    version_id = object_info.version_id

    Path(file_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    logger.info("Downloading object: %s", object_name)

    result = client.fget_object(
        bucket_name=bucket_name,
        object_name=object_name,
        file_path=str(file_path),
        version_id=version_id
    )

    verify_checksum(file_path, expected_checksum)

    logger.info("Checksum verification successful: %s", object_name)

    return result


if __name__ == "__main__":

    configure_logging()

    verify_bucket()

    object_name = (
        "smard/generation/2026/11/"
        "Actual_generation_202611010000_202612010000_Hour.csv"
    )

    file_path = "data/downloaded/generation.csv"

    download_file(object_name, file_path)

    logger.info("Download successful")