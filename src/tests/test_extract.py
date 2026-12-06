from unittest.mock import MagicMock
from src.usgs_pipeline.extract import USGSExtractor
from requests.exceptions import HTTPError
import pytest
from src.usgs_pipeline.exceptions import ExtractionError

mock_response = MagicMock()


def test_mock_response():
    mock_response.json.return_value = {"features": []}

    result = mock_response.json()
    assert result == {
        "features": []
    }, "The mock response JSON does not match the expected value."


def test_extract_earthquakes_success(monkeypatch):
    monkeypatch.setenv("USGS_URL", "https://earthquake.usgs.gov/fdsnws/event/1/query")
    monkeypatch.setenv("AWS_REGION", "us-east-1")
    monkeypatch.setenv("S3_BUCKET", "usgs-test-bucket")
    monkeypatch.setenv("S3_PREFIX", "test/raw/")

    extractor = USGSExtractor()
    extractor.session.get = MagicMock(return_value=mock_response)

    # Call the method under test
    result = extractor.extract_earthquakes(
        start_time="2023-01-01T00:00:00",
        end_time="2023-01-02T00:00:00",
        limit=10,
        offset=1,
    )

    # Assert that the result is as expected
    # Assert that the extractor returned the expected data
    assert result == {"features": []}

    # Assert that the HTTP request was constructed correctly

    extractor.session.get.assert_called_once_with(
        extractor.usgs_url,
        params={
            "format": "geojson",
            "starttime": "2023-01-01T00:00:00",
            "endtime": "2023-01-02T00:00:00",
            "minmagnitude": 4,
            "limit": 10,
            "offset": 1,
            "orderby": "time-asc",
        },
        timeout=30,
    )


def test_extract_earthquakes_failure(monkeypatch):
    monkeypatch.setenv("USGS_URL", "https://earthquake.usgs.gov/fdsnws/event/1/query")
    monkeypatch.setenv("AWS_REGION", "us-east-1")
    monkeypatch.setenv("S3_BUCKET", "usgs-test-bucket")
    monkeypatch.setenv("S3_PREFIX", "test/raw/")

    extractor = USGSExtractor()
    extractor.session.get = MagicMock(side_effect=HTTPError("503 Service Unavailable"))

    # Call the method under test
    with pytest.raises(
        ExtractionError, match="API request failed: 503 Service Unavailable"
    ):
        extractor.extract_earthquakes(
            start_time="2023-01-01T00:00:00",
            end_time="2023-01-02T00:00:00",
            limit=10,
            offset=1,
        )
