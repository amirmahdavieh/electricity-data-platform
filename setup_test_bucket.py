from dotenv import load_dotenv
from setup_minio_access import setup_test_bucket


if __name__ == "__main__":

    load_dotenv()

    setup_test_bucket()