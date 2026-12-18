from contextlib import contextmanager

from ingestion.database import get_connection


LOCK_IDS = {
    "electricity_generation": 1001,
    "day_ahead_prices": 1002
}


@contextmanager
def ingestion_lock(table_name):

    lock_id = LOCK_IDS[table_name]

    with get_connection() as connection:

        connection.autocommit = True

        with connection.cursor() as cursor:

            cursor.execute(
                "SELECT pg_advisory_lock(%s)",
                (lock_id,)
            )

            try:

                yield

            finally:

                cursor.execute(
                    "SELECT pg_advisory_unlock(%s)",
                    (lock_id,)
                )