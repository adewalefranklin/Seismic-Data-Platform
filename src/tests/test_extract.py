from unittest.mock import MagicMock, call
from src.usgs_pipeline.extract import USGSExtractor
from requests.exceptions import HTTPError
import pytest
from src.usgs_pipeline.exceptions import ExtractionError, ValidationError


@pytest.fixture
def test_config(monkeypatch):
    monkeypatch.setenv(
        "USGS_URL",
        "https://earthquake.usgs.gov/fdsnws/event/1/query",
    )
    monkeypatch.setenv("AWS_REGION", "us-east-1")
    monkeypatch.setenv("S3_BUCKET", "usgs-test-bucket")
    monkeypatch.setenv("S3_PREFIX", "test/raw/")


mock_response = MagicMock()


def test_mock_response():
    mock_response.json.return_value = {"features": []}

    result = mock_response.json()
    assert result == {
        "features": []
    }, "The mock response JSON does not match the expected value."


def test_extract_earthquakes_success(test_config):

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


def test_extract_earthquakes_failure(test_config):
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


def test_extract_http_status_failure(test_config):
    # Create the extractor
    extractor = USGSExtractor()

    # Create a simulated HTTP response
    mock_response = MagicMock()

    # Simulate an HTTP 404 error when checking the response status
    mock_response.raise_for_status.side_effect = HTTPError("404 Not Found")

    # Make the HTTP GET request return our mocked response
    extractor.session.get = MagicMock(return_value=mock_response)

    # Act and Assert: Verify the extractor raises ExtractionError
    with pytest.raises(
        ExtractionError,
        match="API request failed: 404 Not Found",
    ):
        extractor.extract_earthquakes(
            start_time="2023-01-01T00:00:00",
            end_time="2023-01-02T00:00:00",
            limit=10,
            offset=1,
        )

    # Verify that the HTTP request was made once
    extractor.session.get.assert_called_once()

    # Verify that the HTTP response status was checked
    mock_response.raise_for_status.assert_called_once()

    # Verify that JSON parsing was never attempted
    mock_response.json.assert_not_called()


def test_extract_all_earthquakes_pagination(test_config):
    extractor = USGSExtractor()

    # Simulate two pages of earthquake records
    page_1 = {"features": ["event_1", "event_2"]}
    page_2 = {"features": ["event_3"]}

    extractor.extract_earthquakes = MagicMock(side_effect=[page_1, page_2])

    # Act: Run actual pagination logic
    result = extractor.extract_all_earthquakes(
        start_time="2023-01-01T00:00:00",
        end_time="2023-01-02T00:00:00",
        limit=2,
    )

    # Assert: Verify all records were collected
    assert result == ["event_1", "event_2", "event_3"]

    extractor.extract_earthquakes.assert_has_calls(
        [
            call(
                start_time="2023-01-01T00:00:00",
                end_time="2023-01-02T00:00:00",
                limit=2,
                offset=1,
                updated_after=None,
            ),
            call(
                start_time="2023-01-01T00:00:00",
                end_time="2023-01-02T00:00:00",
                limit=2,
                offset=3,
                updated_after=None,
            ),
        ]
    )

    assert extractor.extract_earthquakes.call_count == 2


def test_pagination_exact_page_boundary(test_config):
    extractor = USGSExtractor()

    # Simulate two pages of earthquake records, with the second page being empty
    page_1 = {"features": ["event_1", "event_2"]}
    page_2 = {"features": []}

    extractor.extract_earthquakes = MagicMock(side_effect=[page_1, page_2])

    # Act: Run actual pagination logic
    result = extractor.extract_all_earthquakes(
        start_time="2023-01-01T00:00:00",
        end_time="2023-01-02T00:00:00",
        limit=2,
    )

    # Assert: Verify all records were collected
    assert result == ["event_1", "event_2"]

    assert extractor.extract_earthquakes.call_args_list == [
        call(
            start_time="2023-01-01T00:00:00",
            end_time="2023-01-02T00:00:00",
            limit=2,
            offset=1,
            updated_after=None,
        ),
        call(
            start_time="2023-01-01T00:00:00",
            end_time="2023-01-02T00:00:00",
            limit=2,
            offset=3,
            updated_after=None,
        ),
    ]

    assert extractor.extract_earthquakes.call_count == 2


def test_http_request_includes_updatedafter(test_config):
    extractor = USGSExtractor()

    # Create a simulated HTTP response
    mock_response = MagicMock()
    mock_response.json.return_value = {"features": []}

    # Mock the HTTP GET request
    extractor.session.get = MagicMock(return_value=mock_response)

    # Act: Execute the real extract_earthquakes method
    result = extractor.extract_earthquakes(
        start_time="2023-01-01T00:00:00",
        end_time="2023-01-02T00:00:00",
        limit=10,
        offset=1,
        updated_after="2023-01-01T12:00:00",
    )

    # Assert: Verify the returned data
    assert result == {"features": []}

    # Assert: Verify the HTTP request parameters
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
            "updatedafter": "2023-01-01T12:00:00",
        },
        timeout=30,
    )


def test_http_request_omits_updatedafter(test_config):
    extractor = USGSExtractor()

    # Create a simulated HTTP response
    mock_response = MagicMock()
    mock_response.json.return_value = {"features": []}

    # Mock the HTTP GET request
    extractor.session.get = MagicMock(return_value=mock_response)

    # Act: Execute the real extract_earthquakes method without updated_after
    result = extractor.extract_earthquakes(
        start_time="2023-01-01T00:00:00",
        end_time="2023-01-02T00:00:00",
        limit=10,
        offset=1,
    )

    # Assert: Verify the returned data
    assert result == {"features": []}

    # Assert: Verify the HTTP request parameters do not include updatedafter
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


def test_extract_invalid_api_response(test_config):
    extractor = USGSExtractor()

    # Create a simulated invalid API response (not a dictionary)
    mock_response = MagicMock()
    mock_response.json.return_value = "invalid_response"

    # Mock the HTTP GET request
    extractor.session.get = MagicMock(return_value=mock_response)

    # Act and Assert: Verify that ValidationError is raised for invalid response
    with pytest.raises(ValidationError, match="Invalid response format"):
        extractor.extract_earthquakes(
            start_time="2023-01-01T00:00:00",
            end_time="2023-01-02T00:00:00",
            limit=10,
            offset=1,
        )


def test_pagination_failure_on_second_page(test_config):
    # Arrange: Supply required test configuration

    extractor = USGSExtractor()

    # Simulate a successful first page and a failure on the second page
    page_1 = {"features": ["event_1", "event_2"]}

    extractor.extract_earthquakes = MagicMock(
        side_effect=[page_1, ExtractionError("API request failed")]
    )

    # Act and Assert: Verify that ExtractionError is raised during pagination
    with pytest.raises(ExtractionError, match="API request failed"):
        extractor.extract_all_earthquakes(
            start_time="2023-01-01T00:00:00",
            end_time="2023-01-02T00:00:00",
            limit=2,
        )

    assert extractor.extract_earthquakes.call_count == 2
