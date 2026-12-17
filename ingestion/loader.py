from psycopg import sql
from ingestion.database import get_connection


def create_ingestion_run(cursor, source_file, storage_info=None):

    if storage_info is None:
        storage_info = {}

    cursor.execute(
        """
        INSERT INTO metadata.ingestion_runs (
            source_file,
            storage_bucket,
            object_name,
            object_version_id,
            checksum_sha256
        )
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id
        """,
        (
            source_file,
            storage_info.get("bucket_name"),
            storage_info.get("object_name"),
            storage_info.get("version_id"),
            storage_info.get("checksum")
        )
    )

    return cursor.fetchone()[0]


def upsert_rows(cursor, rows, table_name, ingestion_id):

    columns = list(rows[0].keys())
    columns.append("ingestion_id")

    column_identifiers = []
    placeholders = []
    update_columns = []

    for column in columns:
        column_identifiers.append(sql.Identifier(column))
        placeholders.append(sql.Placeholder())

        if column != "start_time":
            update_columns.append(
                sql.SQL("{} = EXCLUDED.{}").format(
                    sql.Identifier(column),
                    sql.Identifier(column)
                )
            )

    query = sql.SQL("""
        INSERT INTO raw.{} ({})
        VALUES ({})
        ON CONFLICT (start_time)
        DO UPDATE SET {}
    """).format(
        sql.Identifier(table_name),
        sql.SQL(", ").join(column_identifiers),
        sql.SQL(", ").join(placeholders),
        sql.SQL(", ").join(update_columns)
    )

    values = []

    for row in rows:
        row_values = []

        for column in columns:
            if column == "ingestion_id":
                row_values.append(ingestion_id)
            else:
                row_values.append(row[column])

        values.append(tuple(row_values))

    cursor.executemany(query, values)


def load_rows(rows, table_name, source_file, storage_info=None):
    
    if len(rows) == 0:
        raise ValueError("Cannot load an empty dataset")

    with get_connection() as conn:
        with conn.cursor() as cursor:
            ingestion_id = create_ingestion_run(
                cursor,
                source_file,
                storage_info
            )

            upsert_rows(
                cursor,
                rows,
                table_name,
                ingestion_id
            )

            cursor.execute(
                """
                UPDATE metadata.ingestion_runs
                SET loaded_row_count = %s
                WHERE id = %s
                """,
                (len(rows), ingestion_id)
            )

    return ingestion_id

