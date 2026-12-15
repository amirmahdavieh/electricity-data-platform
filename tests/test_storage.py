import pytest

from ingestion.checksum import calculate_checksum
from ingestion.storage import (
    upload_file,
    download_file,
    get_object_info,
    get_storage_client,
    get_bucket_name
)


def test_upload_file(test_storage, tmp_path):

    file_path = tmp_path / "generation.csv"
    file_path.write_bytes(b"biomass;1250")

    object_name = test_storage + "generation.csv"

    result = upload_file(file_path, object_name)

    assert result["uploaded"] is True
    assert result["bucket_name"] == "electricity-test-data"
    assert result["object_name"] == object_name
    assert result["version_id"] is not None
    assert result["checksum"] == calculate_checksum(file_path)


def test_checksum_metadata(test_storage, tmp_path):

    file_path = tmp_path / "generation.csv"
    file_path.write_bytes(b"biomass;1250")

    object_name = test_storage + "generation.csv"

    result = upload_file(file_path, object_name)

    object_info = get_object_info(
        object_name,
        result["version_id"]
    )

    assert object_info.metadata.get(
        "x-amz-meta-sha256"
    ) == calculate_checksum(file_path)


def test_duplicate_upload(test_storage, tmp_path):

    file_path = tmp_path / "generation.csv"
    file_path.write_bytes(b"biomass;1250")

    object_name = test_storage + "generation.csv"

    first_result = upload_file(file_path, object_name)

    second_result = upload_file(file_path, object_name)

    assert first_result["uploaded"] is True
    assert second_result["uploaded"] is False

    assert first_result["version_id"] == second_result["version_id"]

    assert first_result["checksum"] == second_result["checksum"]


def test_changed_file_upload(test_storage, tmp_path):

    file_path = tmp_path / "generation.csv"
    file_path.write_bytes(b"biomass;1250")

    object_name = test_storage + "generation.csv"

    first_result = upload_file(file_path, object_name)

    file_path.write_bytes(b"biomass;1300")

    second_result = upload_file(file_path, object_name)

    assert second_result["uploaded"] is True

    assert first_result["version_id"] != second_result["version_id"]

    assert first_result["checksum"] != second_result["checksum"]


def test_download_file(test_storage, tmp_path):

    original_file = tmp_path / "original.csv"
    downloaded_file = tmp_path / "downloaded.csv"

    original_file.write_bytes(b"biomass;1250")

    object_name = test_storage + "generation.csv"

    result = upload_file(original_file, object_name)

    download_file(
        object_name,
        downloaded_file,
        result["version_id"]
    )

    assert downloaded_file.exists()

    assert original_file.read_bytes() == downloaded_file.read_bytes()


def test_download_previous_version(test_storage, tmp_path):

    file_path = tmp_path / "generation.csv"
    downloaded_file = tmp_path / "previous.csv"

    object_name = test_storage + "generation.csv"

    file_path.write_bytes(b"biomass;1250")

    first_result = upload_file(file_path, object_name)

    file_path.write_bytes(b"biomass;1300")

    upload_file(file_path, object_name)

    download_file(
        object_name,
        downloaded_file,
        first_result["version_id"]
    )

    assert downloaded_file.read_bytes() == b"biomass;1250"


def test_missing_object(test_storage):

    object_name = test_storage + "missing.csv"

    assert get_object_info(object_name) is None


def test_missing_local_file(test_storage, tmp_path):

    file_path = tmp_path / "missing.csv"

    object_name = test_storage + "missing.csv"

    with pytest.raises(FileNotFoundError):

        upload_file(file_path, object_name)


def test_download_invalid_checksum(test_storage, tmp_path):

    file_path = tmp_path / "generation.csv"
    downloaded_file = tmp_path / "downloaded.csv"

    file_path.write_bytes(b"biomass;1250")

    object_name = test_storage + "generation.csv"

    client = get_storage_client()

    result = client.fput_object(
        bucket_name=get_bucket_name(),
        object_name=object_name,
        file_path=str(file_path),
        content_type="text/csv",
        metadata={"sha256": "a" * 64}
    )

    with pytest.raises(ValueError, match="Checksum mismatch"):

        download_file(
            object_name,
            downloaded_file,
            result.version_id
        )