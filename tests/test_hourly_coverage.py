import pytest

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from ingestion.parser import parse_rows
from ingestion.validator import validate_rows
from ingestion.hourly_coverage import (
    expected_hour_starts,
    validate_hourly_coverage
)


def make_rows(start_date, end_date):

    rows = []

    for hour in expected_hour_starts(start_date, end_date):

        local_start = hour.astimezone(
            ZoneInfo("Europe/Berlin")
        ).replace(tzinfo=None)

        local_end = local_start + timedelta(hours=1)

        rows.append({
            "start_time": local_start.strftime(
                "%b %d, %Y %I:%M %p"
            ),
            "end_time": local_end.strftime(
                "%b %d, %Y %I:%M %p"
            ),
            "wind_onshore_mwh": "12000"
        })

    return rows


@pytest.mark.parametrize(
    "start_date, end_date, expected_count",
    [
        ("2026-03-29", "2026-03-30", 23),
        ("2026-10-25", "2026-10-26", 25),
        ("2026-11-01", "2026-11-02", 24)
    ]
)
def test_expected_hours(start_date, end_date, expected_count):

    hours = expected_hour_starts(start_date, end_date)

    assert len(hours) == expected_count


def test_autumn_transition():

    rows = make_rows("2026-10-25", "2026-10-26")

    parsed = parse_rows(
        rows,
        "2026-10-25",
        "2026-10-26"
    )

    assert len(parsed) == 25

    assert parsed[2]["start_time"] == datetime(
        2026, 10, 25, 0, tzinfo=timezone.utc
    )

    assert parsed[3]["start_time"] == datetime(
        2026, 10, 25, 1, tzinfo=timezone.utc
    )

    validate_rows(parsed)

    validate_hourly_coverage(
        parsed,
        "2026-10-25",
        "2026-10-26"
    )


def test_spring_transition():

    rows = make_rows("2026-03-29", "2026-03-30")

    parsed = parse_rows(
        rows,
        "2026-03-29",
        "2026-03-30"
    )

    assert len(parsed) == 23

    assert parsed[2]["start_time"] == datetime(
        2026, 3, 29, 1, tzinfo=timezone.utc
    )

    validate_rows(parsed)

    validate_hourly_coverage(
        parsed,
        "2026-03-29",
        "2026-03-30"
    )


def test_incomplete_dataset():

    rows = make_rows("2026-11-01", "2026-11-02")

    rows.pop()

    with pytest.raises(ValueError):

        parse_rows(
            rows,
            "2026-11-01",
            "2026-11-02"
        )


def test_incorrect_row_order():

    rows = make_rows("2026-11-01", "2026-11-02")

    rows[0], rows[1] = rows[1], rows[0]

    with pytest.raises(ValueError):

        parse_rows(
            rows,
            "2026-11-01",
            "2026-11-02"
        )


def test_missing_hour():

    rows = make_rows("2026-11-01", "2026-11-02")

    parsed = parse_rows(
        rows,
        "2026-11-01",
        "2026-11-02"
    )

    parsed.pop()

    with pytest.raises(ValueError, match="Missing hours"):

        validate_hourly_coverage(
            parsed,
            "2026-11-01",
            "2026-11-02"
        )


def test_duplicate_hour():

    rows = make_rows("2026-11-01", "2026-11-02")

    parsed = parse_rows(
        rows,
        "2026-11-01",
        "2026-11-02"
    )

    parsed.append(parsed[0])

    with pytest.raises(ValueError, match="Duplicate hour"):

        validate_hourly_coverage(
            parsed,
            "2026-11-01",
            "2026-11-02"
        )