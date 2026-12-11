from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo


def map_columns(rows, column_mapping):

    mapped_rows = []

    for row in rows:

        # A dictionary for the new row
        mapped_row = {}

        # Column mapping
        for csv_column, db_column in column_mapping.items():

            mapped_row[db_column] = row[csv_column]

        mapped_rows.append(mapped_row)

    return mapped_rows


def parse_number(value):

    value = value.strip()

    if value == "-" or value == "":
        return None

    value = value.replace(",", "")

    return Decimal(value)


# Timezone information ensures that electricity, weather and other
# European datasets can be combined using correctly aligned timestamps.
def parse_timestamp(value):

    timestamp = datetime.strptime(value, "%b %d, %Y %I:%M %p")

    timestamp = timestamp.replace(tzinfo=ZoneInfo("Europe/Berlin"))

    return timestamp

def parse_rows(rows):
    parsed_rows = []

    for row in rows:
        parsed_row = {}

        for column, value in row.items():

            if column == "start_time" or column == "end_time":
                parsed_row[column] = parse_timestamp(value)
            else:
                parsed_row[column] = parse_number(value)

        parsed_rows.append(parsed_row)

    return parsed_rows


if __name__ == "__main__":
    from ingestion.csv_reader import read_csv
    from ingestion.column_mappings import GENERATION_MAPPING

    rows = read_csv(
        "data/raw/Actual_generation_202611010000_202612010000_Hour.csv"
    )

    mapped_rows = map_columns(rows, GENERATION_MAPPING)

    parsed_rows = parse_rows(mapped_rows)

    for column, value in parsed_rows[0].items():
        print(column, value, type(value))

