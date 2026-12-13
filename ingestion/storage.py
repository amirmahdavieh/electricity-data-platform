import os

from pathlib import Path
from minio import Minio
from dotenv import load_dotenv

load_dotenv()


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

    return bucket_name


# Uploads a file directly from the local filesystem
def upload_file(file_path, object_name):

    if not Path(file_path).is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    client = get_storage_client()
    bucket_name = get_bucket_name()

    result = client.fput_object(
        bucket_name=bucket_name,
        object_name=object_name,
        file_path=str(file_path),
        content_type="text/csv"     # Format of the stored object
    )

    return result


def download_file(object_name, file_path, version_id=None):

    client = get_storage_client()
    bucket_name = get_bucket_name()

    Path(file_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    result = client.fget_object(
        bucket_name=bucket_name,
        object_name=object_name,
        file_path=str(file_path),
        version_id=version_id
    )

    return result

if __name__ == "__main__":
    verify_bucket()

    generation_object = (
        "smard/generation/2026/11/"
        "Actual_generation_202611010000_202612010000_Hour.csv"
    )

    prices_object = (
        "smard/day_ahead_prices/2026/11/"
        "Day-ahead_prices_202611010000_202612010000_Hour.csv"
    )

    download_file(
        generation_object,
        "data/downloaded/generation.csv"
    )

    download_file(
        prices_object,
        "data/downloaded/prices.csv"
    )

    print("Generation download successful")
    print("Prices download successful")