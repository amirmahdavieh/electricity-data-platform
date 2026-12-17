from psycopg import sql

from ingestion.database import get_connection


ALLOWED_TABLES = {
    "electricity_generation",
    "day_ahead_prices"
}


def is_version_ingested(table_name, storage_info):

    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Invalid table: {table_name}")

    if not storage_info["version_id"]:
        return False

    query = sql.SQL("""
        SELECT EXISTS (
            SELECT 1
            FROM metadata.ingestion_runs AS i

            JOIN raw.{} AS r
                ON r.ingestion_id = i.id

            WHERE i.storage_bucket = %s
              AND i.object_name = %s
              AND i.object_version_id = %s
              AND i.checksum_sha256 = %s
              AND i.loaded_row_count > 0

            GROUP BY i.id, i.loaded_row_count

            HAVING COUNT(*) = i.loaded_row_count
        )
    """).format(sql.Identifier(table_name))

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (
                    storage_info["bucket_name"],
                    storage_info["object_name"],
                    storage_info["version_id"],
                    storage_info["checksum"]
                )
            )

            return cursor.fetchone()[0]