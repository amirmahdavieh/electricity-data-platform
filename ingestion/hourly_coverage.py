from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


def expected_hour_starts(start_date, end_date):

    berlin = ZoneInfo("Europe/Berlin")

    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    start = start.replace(tzinfo=berlin)
    end = end.replace(tzinfo=berlin)

    start = start.astimezone(timezone.utc)
    end = end.astimezone(timezone.utc)

    if start >= end:
        raise ValueError("Invalid date range")

    hours = []

    current = start

    while current < end:

        hours.append(current)


        current += timedelta(hours=1)

    return hours


def validate_hourly_coverage(rows, start_date, end_date):

    expected = set(
        expected_hour_starts(start_date, end_date)
    )

    actual = set()

    for row in rows:

        start = row["start_time"]
        end = row["end_time"]

        if start.utcoffset() is None or end.utcoffset() is None:
            raise ValueError("Timezone information is missing")

        start = start.astimezone(timezone.utc)
        end = end.astimezone(timezone.utc)

        if start in actual:
            raise ValueError(f"Duplicate hour: {start}")

        if end - start != timedelta(hours=1):
            raise ValueError(f"Invalid hourly interval: {start}")

        actual.add(start)

    missing = expected - actual
    unexpected = actual - expected

    if missing:
        raise ValueError(f"Missing hours: {len(missing)}")

    if unexpected:
        raise ValueError(f"Unexpected hours: {len(unexpected)}")