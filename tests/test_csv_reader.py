from ingestion.csv_reader import read_csv


def test_read_csv(tmp_path):
    file_path = tmp_path / "test.csv"

    file_path.write_text(
        "Start date;Biomass\n"
        "2026-11-01;1250.50\n"
        "2026-11-02;1300.75\n",
        encoding="utf-8"
    )

    result = read_csv(file_path)

    assert len(result) == 2

    assert result[0] == {
        "Start date": "2026-11-01",
        "Biomass": "1250.50"
    }

    assert result[1] == {
        "Start date": "2026-11-02",
        "Biomass": "1300.75"
    }


def test_read_empty_csv(tmp_path):
    file_path = tmp_path / "empty.csv"

    file_path.write_text(
        "Start date;Biomass\n",
        encoding="utf-8"
    )

    result = read_csv(file_path)

    assert result == []