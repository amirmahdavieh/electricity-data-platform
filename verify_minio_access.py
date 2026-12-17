from dotenv import load_dotenv
from minio.error import S3Error

from ingestion.minio_access import BUCKETS, client_for


def verify(role, other_role):

    client = client_for(role)

    if not client.bucket_exists(BUCKETS[role]):
        raise RuntimeError("Missing bucket for " + role)

    try:

        client.bucket_exists(BUCKETS[other_role])

    except S3Error as error:

        if error.code != "AccessDenied":
            raise

        print(role, "can access its own bucket. Other bucket denied.")

        return

    raise RuntimeError("Expected AccessDenied for " + role)


if __name__ == "__main__":

    load_dotenv()

    verify("ingestion", "test")

    verify("test", "ingestion")