import pytest
import requests

from unittest.mock import Mock, call

from extraction import smard
from extraction.config import GENERATION_MODULE_IDS


def make_response(status_code, content=b"", content_type="text/csv"):

    response = requests.Response()

    response.status_code = status_code
    response._content = content
    response.headers["Content-Type"] = content_type

    return response


@pytest.fixture
def mock_http(monkeypatch):

    post = Mock()
    sleep = Mock()

    monkeypatch.setattr(smard.requests, "post", post)
    monkeypatch.setattr(smard.time, "sleep", sleep)

    return post, sleep


def test_to_timestamp():

    result = smard.to_timestamp("2026-11-01")

    assert result == 1793487600000


def test_daylight_saving():

    start = smard.to_timestamp("2026-03-29")
    end = smard.to_timestamp("2026-03-30")

    assert end - start == 23 * 60 * 60 * 1000


def test_build_payload():

    payload = smard.build_payload(
        GENERATION_MODULE_IDS,
        "2026-11-01",
        "2026-12-01"
    )

    request = payload["request_form"][0]

    assert request["format"] == "CSV"
    assert request["language"] == "en"
    assert request["region"] == "DE"
    assert request["resolution"] == "hour"
    assert request["moduleIds"] == GENERATION_MODULE_IDS
    assert request["timestamp_from"] == 1793487600000
    assert request["timestamp_to"] == 1796079600000
    assert request["type"] == "discrete"


def test_invalid_date_range():

    with pytest.raises(ValueError):

        smard.build_payload(
            GENERATION_MODULE_IDS,
            "2026-12-01",
            "2026-11-01"
        )


def test_download_csv(mock_http, tmp_path):

    post, sleep = mock_http

    content = b"start_time;wind_mwh\n2026-11-01;12000\n"

    post.return_value = make_response(
        200,
        content,
        "application/octet-stream;charset=UTF-8"
    )

    file_path = tmp_path / "generation.csv"

    result = smard.download_csv(
        GENERATION_MODULE_IDS,
        "2026-11-01",
        "2026-12-01",
        file_path
    )

    assert result == file_path
    assert file_path.exists()
    assert file_path.read_bytes() == content

    post.assert_called_once()
    sleep.assert_not_called()


def test_retry_success(mock_http):

    post, sleep = mock_http

    post.side_effect = [
        make_response(503),
        requests.exceptions.Timeout(),
        make_response(200, b"test data")
    ]

    response = smard.send_request({})

    assert response.status_code == 200
    assert post.call_count == 3

    assert sleep.call_args_list == [
        call(5),
        call(10)
    ]


def test_max_attempts(mock_http):

    post, sleep = mock_http

    post.return_value = make_response(503)

    with pytest.raises(requests.exceptions.HTTPError):

        smard.send_request({})

    assert post.call_count == 3
    assert sleep.call_count == 2


def test_connection_error(mock_http):

    post, sleep = mock_http

    post.side_effect = requests.exceptions.ConnectionError()

    with pytest.raises(requests.exceptions.ConnectionError):

        smard.send_request({})

    assert post.call_count == 3
    assert sleep.call_count == 2


@pytest.mark.parametrize("status_code", [400, 403, 429])
def test_non_retryable_error(mock_http, status_code):

    post, sleep = mock_http

    post.return_value = make_response(status_code)

    with pytest.raises(requests.exceptions.HTTPError):

        smard.send_request({})

    post.assert_called_once()
    sleep.assert_not_called()


def test_retry_after(mock_http):

    post, sleep = mock_http

    response = make_response(503)
    response.headers["Retry-After"] = "60"

    post.return_value = response

    with pytest.raises(requests.exceptions.HTTPError):

        smard.send_request({})

    post.assert_called_once()
    sleep.assert_not_called()


def test_invalid_content_type(mock_http, tmp_path):

    post, sleep = mock_http

    post.return_value = make_response(
        200,
        b"<html>Error</html>",
        "text/html"
    )

    file_path = tmp_path / "generation.csv"

    with pytest.raises(ValueError):

        smard.download_csv(
            GENERATION_MODULE_IDS,
            "2026-11-01",
            "2026-12-01",
            file_path
        )

    assert not file_path.exists()


def test_empty_response(mock_http, tmp_path):

    post, sleep = mock_http

    post.return_value = make_response(200, b"")

    file_path = tmp_path / "generation.csv"

    with pytest.raises(ValueError):

        smard.download_csv(
            GENERATION_MODULE_IDS,
            "2026-11-01",
            "2026-12-01",
            file_path
        )

    assert not file_path.exists()