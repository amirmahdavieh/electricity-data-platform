import pytest

from ingestion.checksum import calculate_checksum, verify_checksum


def test_calculate_checksum(tmp_path):

    file_path = tmp_path / "test.csv"

    file_path.write_bytes(b"hello")

    result = calculate_checksum(file_path)

    assert result == (
        "2cf24dba5fb0a30e26e83b2ac5b9e29e"
        "1b161e5c1fa7425e73043362938b9824"
    )


def test_identical_files(tmp_path):

    first_file = tmp_path / "first.csv"
    second_file = tmp_path / "second.csv"

    first_file.write_bytes(b"biomass;1250")
    second_file.write_bytes(b"biomass;1250")

    assert calculate_checksum(first_file) == calculate_checksum(second_file)


def test_different_files(tmp_path):

    first_file = tmp_path / "first.csv"
    second_file = tmp_path / "second.csv"

    first_file.write_bytes(b"biomass;1250")
    second_file.write_bytes(b"biomass;1300")

    assert calculate_checksum(first_file) != calculate_checksum(second_file)


def test_verify_correct_checksum(tmp_path):

    file_path = tmp_path / "test.csv"

    file_path.write_bytes(b"biomass;1250")

    checksum = calculate_checksum(file_path)

    assert verify_checksum(file_path, checksum) is True


def test_verify_incorrect_checksum(tmp_path):

    file_path = tmp_path / "test.csv"

    file_path.write_bytes(b"biomass;1250")

    with pytest.raises(ValueError, match="Checksum mismatch"):

        verify_checksum(file_path, "a" * 64)


def test_checksum_large_file(tmp_path):

    file_path = tmp_path / "test.csv"

    file_path.write_bytes(b"a" * 20000)

    import hashlib

    expected_checksum = hashlib.sha256(b"a" * 20000).hexdigest()

    assert calculate_checksum(file_path) == expected_checksum