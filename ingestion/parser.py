from decimal import Decimal
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from ingestion.hourly_coverage import expected_hour_starts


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


def parse_local_timestamp(value):

    return datetime.strptime(value, "%b %d, %Y %I:%M %p")


# Timezone information ensures that electricity, weather and other
# European datasets can be combined using correctly aligned timestamps.
def parse_timestamp(value):

    timestamp = parse_local_timestamp(value)

    berlin = ZoneInfo("Europe/Berlin")

    first = timestamp.replace(tzinfo=berlin, fold=0)
    second = timestamp.replace(tzinfo=berlin, fold=1)

    if first.utcoffset() != second.utcoffset():
        raise ValueError(
            f"Ambiguous or nonexistent timestamp: {value}"
        )

    return first


def parse_hourly_interval(row, expected_start):

    berlin = ZoneInfo("Europe/Berlin")

    expected_end = expected_start + timedelta(hours=1)

    local_start = expected_start.astimezone(berlin)
    local_end = expected_end.astimezone(berlin)

    local_start = local_start.replace(tzinfo=None)
    local_end = local_end.replace(tzinfo=None)

    csv_start = parse_local_timestamp(row["start_time"])
    csv_end = parse_local_timestamp(row["end_time"])

    if csv_start != local_start:
        raise ValueError(f"Unexpected start time: {csv_start}")

    nominal_end = local_start + timedelta(hours=1)

    if csv_end not in (local_end, nominal_end):
        raise ValueError(f"Unexpected end time: {csv_end}")

    return expected_start, expected_end


def parse_rows(rows, start_date=None, end_date=None):

    parsed_rows = []

    expected_hours = None

    if (start_date is None) != (end_date is None):
        raise ValueError("Both dates must be provided")

    if start_date is not None:

        expected_hours = expected_hour_starts(
            start_date,
            end_date
        )

        if len(rows) != len(expected_hours):

            raise ValueError(
                f"Expected {len(expected_hours)} rows, "
                f"received {len(rows)}"
            )

    for index, row in enumerate(rows):

        parsed_row = {}

        if expected_hours is not None:

            start, end = parse_hourly_interval(
                row,
                expected_hours[index]
            )

            parsed_row["start_time"] = start
            parsed_row["end_time"] = end

        for column, value in row.items():

            if column == "start_time" or column == "end_time":

                if expected_hours is None:
                    parsed_row[column] = parse_timestamp(value)

            else:
                parsed_row[column] = parse_number(value)

        parsed_rows.append(parsed_row)

    return parsed_rows