from psycopg import sql
from ingestion.database import get_connection


def create_ingestion_run(cursor, source_file):

    cursor.execute(
        """
        INSERT INTO metadata.ingestion_runs (source_file)
        VALUES (%s)
        RETURNING id
        """,
        (source_file,)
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


def load_rows(rows, table_name, source_file):

    if len(rows) == 0:
        raise ValueError("Cannot load an empty dataset")

    with get_connection() as conn:
        with conn.cursor() as cursor:
            ingestion_id = create_ingestion_run(
                cursor, source_file
            )

            upsert_rows(
                cursor, rows, table_name, ingestion_id
            )

    return ingestion_id

