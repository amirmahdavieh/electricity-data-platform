import pytest

from datetime import datetime, timedelta, timezone
from decimal import Decimal

from ingestion.validator import validate_columns, validate_rows


def create_test_row():
    start_time = datetime(
        2026, 11, 1, 0, 0,
        tzinfo=timezone.utc
    )

    return {
        "start_time": start_time,
        "end_time": start_time + timedelta(hours=1),
        "biomass_mwh": Decimal("1250.50")
    }


def test_valid_columns():
    rows = [{"Biomass": "1250.50"}]

    mapping = {"Biomass": "biomass_mwh"}

    validate_columns(rows, mapping)


def test_missing_column():
    rows = [{"Biomass": "1250.50"}]

    mapping = {"Hydropower": "hydropower_mwh"}

    with pytest.raises(ValueError, match="Missing column"):
        validate_columns(rows, mapping)


def test_empty_dataset():
    with pytest.raises(ValueError, match="Dataset is empty"):
        validate_columns([], {})


def test_valid_rows():
    rows = [create_test_row()]

    validate_rows(rows)


def test_duplicate_timestamp():
    rows = [
        create_test_row(),
        create_test_row()
    ]

    with pytest.raises(ValueError, match="Duplicate timestamp"):
        validate_rows(rows)


def test_invalid_time_interval():
    row = create_test_row()

    row["end_time"] = row["start_time"]

    with pytest.raises(ValueError, match="Invalid time interval"):
        validate_rows([row])


def test_invalid_hourly_resolution():
    row = create_test_row()

    row["end_time"] = row["start_time"] + timedelta(minutes=30)

    with pytest.raises(ValueError, match="Invalid hourly resolution"):
        validate_rows([row])


def test_missing_numerical_value():
    row = create_test_row()

    row["biomass_mwh"] = None

    validate_rows([row])


def test_invalid_numerical_value():
    row = create_test_row()

    row["biomass_mwh"] = Decimal("NaN")

    with pytest.raises(ValueError, match="Invalid numerical value"):
        validate_rows([row])