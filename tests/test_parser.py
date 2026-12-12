from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo

from ingestion.parser import (
    parse_number,
    parse_timestamp,
    map_columns,
    parse_rows
)


def test_parse_number():
    assert parse_number("125.50") == Decimal("125.50")


def test_parse_number_with_separator():
    assert parse_number("1,250.50") == Decimal("1250.50")


def test_parse_negative_number():
    assert parse_number("-25.50") == Decimal("-25.50")


def test_parse_missing_number():
    assert parse_number("-") is None


def test_parse_empty_number():
    assert parse_number("") is None


def test_parse_timestamp():
    result = parse_timestamp("Nov 1, 2026 12:00 AM")

    expected = datetime(
        2026, 11, 1, 0, 0,
        tzinfo=ZoneInfo("Europe/Berlin")
    )

    assert result == expected


def test_map_columns():
    rows = [
        {"Biomass [MWh]": "1250.50"}
    ]

    mapping = {
        "Biomass [MWh]": "biomass_mwh"
    }

    result = map_columns(rows, mapping)

    assert result == [
        {"biomass_mwh": "1250.50"}
    ]


def test_parse_rows():
    rows = [
        {
            "start_time": "Nov 1, 2026 12:00 AM",
            "end_time": "Nov 1, 2026 01:00 AM",
            "biomass_mwh": "1,250.50",
            "nuclear_mwh": "-"
        }
    ]

    result = parse_rows(rows)

    assert result[0]["biomass_mwh"] == Decimal("1250.50")
    assert result[0]["nuclear_mwh"] is None
    assert isinstance(result[0]["start_time"], datetime)
    assert isinstance(result[0]["end_time"], datetime)