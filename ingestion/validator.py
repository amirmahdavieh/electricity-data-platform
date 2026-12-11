from datetime import timedelta, timezone


def validate_columns(rows, column_mapping):
    if len(rows) == 0:
        raise ValueError("Dataset is empty")

    for column in column_mapping:
        if column not in rows[0]:
            raise ValueError(f"Missing column: {column}")


def validate_rows(rows):
    if len(rows) == 0:
        raise ValueError("Dataset is empty")

    seen_timestamps = set()

    for row_number, row in enumerate(rows, start=1):
        start_time = row["start_time"].astimezone(timezone.utc)
        end_time = row["end_time"].astimezone(timezone.utc)

        if start_time in seen_timestamps:
            raise ValueError(f"Duplicate timestamp at row {row_number}")

        seen_timestamps.add(start_time)

        if end_time <= start_time:
            raise ValueError(f"Invalid time interval at row {row_number}")

        if end_time - start_time != timedelta(hours=1):
            raise ValueError(f"Invalid hourly resolution at row {row_number}")

        for column, value in row.items():
            if column == "start_time" or column == "end_time":
                continue

            if value is not None and not value.is_finite():     # Invalid when NaN or Infinity
                raise ValueError(
                    f"Invalid numerical value in {column} at row {row_number}"
                )

